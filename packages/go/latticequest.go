// Package latticequest teaches post-quantum cryptography with small lattice
// puzzles and a toy LWE scheme. It is toy maths for teaching, not security.
// Every port must reproduce spec/vectors.json.
package latticequest

import (
	_ "embed"
	"encoding/json"
	"errors"
	"regexp"
	"strconv"
	"strings"
)

//go:embed spec.json
var specJSON []byte

type Algorithm struct{ ID, Name, Job, Verdict, Use, Why string }

type rule struct {
	ID, Algorithm, Pattern string
	HybridOk               bool
	re                     *regexp.Regexp
}

type SpecData struct {
	Name, Version, Checked, Hybrid string
	Algorithms                     []Algorithm
	Rules                          []rule
}

// Spec is the shared content that every port ships.
var Spec SpecData
var hybrid *regexp.Regexp

func init() {
	if err := json.Unmarshal(specJSON, &Spec); err != nil {
		panic(err)
	}
	hybrid = regexp.MustCompile("(?i)" + Spec.Hybrid)
	for i := range Spec.Rules {
		Spec.Rules[i].re = regexp.MustCompile("(?i)" + Spec.Rules[i].Pattern)
	}
}

// Rng is mulberry32. Predictable on purpose; never use it for keys.
type Rng struct{ state uint32 }

func NewRng(seed uint32) *Rng { return &Rng{seed} }

func (r *Rng) Next() uint32 {
	r.state += 0x6d2b79f5
	t := r.state
	t = (t ^ t>>15) * (t | 1)
	t ^= t + (t^t>>7)*(t|61)
	return t ^ t>>14
}

func (r *Rng) Int(n int) int { return int(r.Next() % uint32(n)) }

type Vec [2]int

type Puzzle struct {
	Seed     uint32 `json:"seed"`
	Level    int    `json:"level"`
	Good     [2]Vec `json:"good"`
	Basis    [2]Vec `json:"basis"`
	Target   Vec    `json:"target"`
	Point    Vec    `json:"point"`
	Solution Vec    `json:"solution"`
	Par      int    `json:"par"`
}

var skew = [6]Vec{{0, 0}, {1, 0}, {1, 1}, {2, 1}, {2, 2}, {3, 2}}

func abs(n int) int { return max(n, -n) }

// NewPuzzle makes a closest-vector puzzle. Level 0 gives the good (private) basis; 1-5 skew it.
func NewPuzzle(seed uint32, level int) (Puzzle, error) {
	if level < 0 || level > 5 {
		return Puzzle{}, errors.New("level must be 0 to 5")
	}
	r := NewRng(seed ^ uint32(level)*0x9e3779b1)
	u := 4 + r.Int(3)
	v := 4 + r.Int(3)
	s1 := r.Int(3) - 1
	s2 := r.Int(3) - 1
	sign := 2*r.Int(2) - 1
	k, m := skew[level][0]*sign, skew[level][1]*sign
	b1 := Vec{u + k*s2, s1 + k*v}
	b2 := Vec{s2 + m*b1[0], v + m*b1[1]}
	x := r.Int(5) - 2
	y := r.Int(5) - 2
	if x == 0 && y == 0 {
		x = 2
	}
	e0 := r.Int(3) - 1
	e1 := r.Int(3) - 1
	pt := Vec{x*u + y*s2, x*s1 + y*v}
	a, b := x*(1+k*m)-y*m, y-x*k
	return Puzzle{seed, level, [2]Vec{{u, s1}, {s2, v}}, [2]Vec{b1, b2},
		Vec{pt[0] + e0, pt[1] + e1}, pt, Vec{a, b}, abs(a) + abs(b)}, nil
}

var isoDate = regexp.MustCompile(`^\d{4}-\d{2}-\d{2}$`)

// Daily is the puzzle everyone gets on a date ("YYYY-MM-DD"), in every language.
func Daily(date string) (Puzzle, error) {
	if !isoDate.MatchString(date) {
		return Puzzle{}, errors.New("date must be YYYY-MM-DD")
	}
	n, err := strconv.ParseUint(strings.ReplaceAll(date, "-", ""), 10, 32)
	if err != nil {
		return Puzzle{}, err
	}
	return NewPuzzle(uint32(n), 3)
}

// Walk reports where a and b steps land, the squared distance to the target, and whether it is solved.
func (p Puzzle) Walk(a, b int) (at Vec, distance2 int, solved bool) {
	f, g := p.Basis[0], p.Basis[1]
	at = Vec{a*f[0] + b*g[0], a*f[1] + b*g[1]}
	dx, dy := at[0]-p.Target[0], at[1]-p.Target[1]
	return at, dx*dx + dy*dy, at == p.Point
}

type ToyKey struct {
	Q int     `json:"q"`
	S []int   `json:"s"`
	A [][]int `json:"A"`
	B []int   `json:"b"`
}

type ToyCiphertext struct {
	U []int
	V int
}

func mod(a, q int) int { return (a%q + q) % q }

func dot(a, b []int) (t int) {
	for i := range a {
		t += a[i] * b[i]
	}
	return t
}

// Keygen makes a toy learning-with-errors key, b = A*s + e (mod q). The usual teaching size is n=4, q=97, m=12, noise=1.
func Keygen(r *Rng, n, q, m, noise int) ToyKey {
	draw := func() []int {
		v := make([]int, n)
		for i := range v {
			v[i] = r.Int(q)
		}
		return v
	}
	k := ToyKey{Q: q, S: draw()}
	for range m {
		row := draw()
		e := r.Int(2*noise+1) - noise
		k.A = append(k.A, row)
		k.B = append(k.B, mod(dot(row, k.S)+e, q))
	}
	return k
}

func (k ToyKey) EncryptBit(r *Rng, bit int) ToyCiphertext {
	c := ToyCiphertext{U: make([]int, len(k.S))}
	if bit != 0 {
		c.V = k.Q / 2
	}
	for i, row := range k.A {
		if r.Int(2) == 0 {
			continue
		}
		for j := range row {
			c.U[j] = (c.U[j] + row[j]) % k.Q
		}
		c.V = (c.V + k.B[i]) % k.Q
	}
	return c
}

func (k ToyKey) DecryptBit(c ToyCiphertext) (raw, bit int) {
	raw = mod(c.V-dot(c.U, k.S), k.Q)
	if 4*raw > k.Q && 4*raw < 3*k.Q {
		bit = 1
	}
	return raw, bit
}

// Mosca returns the years of exposure; above zero means act now.
func Mosca(secrecy, migration, threat float64) float64 { return secrecy + migration - threat }

func Lookup(name string) (Algorithm, bool) {
	key := strings.ToLower(strings.TrimSpace(name))
	for _, a := range Spec.Algorithms {
		if a.ID == key || strings.ToLower(a.Name) == key {
			return a, true
		}
	}
	return Algorithm{}, false
}

type Hit struct {
	Line      int
	Rule, Use string
}

// Scan flags lines naming public-key algorithms due for replacement. A text match, not proof of use.
func Scan(text string) (hits []Hit) {
	for i, line := range strings.Split(text, "\n") {
		line = strings.TrimSuffix(line, "\r")
		isHybrid := hybrid.MatchString(line)
		for _, r := range Spec.Rules {
			if r.re.MatchString(line) && !(r.HybridOk && isHybrid) {
				a, _ := Lookup(r.Algorithm)
				hits = append(hits, Hit{i + 1, r.ID, a.Use})
			}
		}
	}
	return hits
}
