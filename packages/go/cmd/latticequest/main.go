// Command latticequest is the terminal edition of Lattice Quest.
package main

import (
	"bufio"
	"bytes"
	"crypto/mldsa"
	"crypto/mlkem"
	"errors"
	"fmt"
	"io/fs"
	"math/rand/v2"
	"os"
	"path/filepath"
	"regexp"
	"strconv"
	"strings"
	"time"

	lq "github.com/AshenWijesingha/latticequest/packages/go"
)

const help = `
  latticequest play [level 0-5]        find the hidden lattice point
  latticequest daily                   today's puzzle, the same in every language
  latticequest scan <path>             list lines naming algorithms due for replacement
  latticequest check <algorithm>       is this algorithm staying or going?
  latticequest mosca <secret> <move> <threat>   years; should you act now?
  latticequest demo                    a real ML-KEM-768 and ML-DSA-65 run
`

var pair = regexp.MustCompile(`^(-?\d+)[\s,]+(-?\d+)$`)

func play(p lq.Puzzle) {
	vec := func(v lq.Vec) string { return fmt.Sprintf("(%d,%d)", v[0], v[1]) }
	fmt.Printf("Find the lattice point nearest the target %s.\nStep A = %s   Step B = %s\n", vec(p.Target), vec(p.Basis[0]), vec(p.Basis[1]))
	fmt.Print("Type how many of each to take, such as: 2 -1. Type q to give up.\n> ")
	in, tries := bufio.NewScanner(os.Stdin), 0
	for in.Scan() {
		line := strings.TrimSpace(in.Text())
		if line == "q" {
			break
		}
		if m := pair.FindStringSubmatch(line); m != nil {
			a, _ := strconv.Atoi(m[1])
			b, _ := strconv.Atoi(m[2])
			tries++
			at, d, ok := p.Walk(a, b)
			if ok {
				fmt.Printf("Solved. Tries: %d.\n", tries)
				return
			}
			fmt.Printf("You are at %s, squared distance %d.\n", vec(at), d)
		} else {
			fmt.Println("Two whole numbers, please, such as: 2 -1")
		}
		fmt.Print("> ")
	}
	fmt.Printf("The answer was %d %d.\n", p.Solution[0], p.Solution[1])
}

var skip = map[string]bool{"node_modules": true, ".git": true, "target": true, "vendor": true, "dist": true, ".venv": true, "__pycache__": true}

func scan(root string) (n int, err error) {
	err = filepath.WalkDir(root, func(path string, d fs.DirEntry, err error) error {
		if err != nil {
			if path == root {
				return err
			}
			return nil
		}
		if d.IsDir() {
			if path != root && skip[d.Name()] {
				return filepath.SkipDir
			}
			return nil
		}
		info, err := d.Info()
		if err != nil || !info.Mode().IsRegular() || (path != root && info.Size() > 1_000_000) {
			return nil
		}
		data, err := os.ReadFile(path)
		if err != nil || bytes.IndexByte(data, 0) >= 0 {
			return nil
		}
		for _, h := range lq.Scan(string(data)) {
			n++
			fmt.Printf("%s:%d: %s -> %s\n", path, h.Line, h.Rule, h.Use)
		}
		return nil
	})
	return n, err
}

func demo() error {
	dk, err := mlkem.GenerateKey768()
	if err != nil {
		return err
	}
	ek := dk.EncapsulationKey()
	sent, ct := ek.Encapsulate()
	got, err := dk.Decapsulate(ct)
	if err != nil {
		return err
	}
	fmt.Printf("ML-KEM-768: public key %d bytes, ciphertext %d bytes, secrets match: %t\n", len(ek.Bytes()), len(ct), bytes.Equal(sent, got))
	sk, err := mldsa.GenerateKey(mldsa.MLDSA65())
	if err != nil {
		return err
	}
	msg := []byte("hello")
	sig, err := sk.Sign(nil, msg, &mldsa.Options{})
	if err != nil {
		return err
	}
	fmt.Printf("ML-DSA-65: signature %d bytes, valid: %t\n", len(sig), mldsa.Verify(sk.PublicKey(), msg, sig, nil) == nil)
	return nil
}

func run(args []string) (int, error) {
	cmd, rest := "", []string{}
	if len(args) > 0 {
		cmd, rest = args[0], args[1:]
	}
	switch {
	case cmd == "play" || cmd == "daily":
		p, err := lq.Daily(time.Now().Format(time.DateOnly))
		if cmd == "play" {
			level := 1
			if len(rest) > 0 {
				if level, err = strconv.Atoi(rest[0]); err != nil {
					return 2, errors.New("level must be 0 to 5")
				}
			}
			p, err = lq.NewPuzzle(rand.Uint32(), level)
		}
		if err != nil {
			return 2, err
		}
		play(p)
	case cmd == "scan" && len(rest) > 0:
		n, err := scan(rest[0])
		if err != nil {
			return 2, err
		}
		fmt.Printf("Lines to review: %d. This matches text; confirm each one before changing it.\n", n)
		if n > 0 {
			return 1, nil
		}
	case cmd == "check" && len(rest) > 0:
		a, ok := lq.Lookup(strings.Join(rest, " "))
		if !ok {
			return 2, errors.New("unknown algorithm")
		}
		fmt.Printf("%s: %s. %s\nUse: %s\n", a.Name, a.Verdict, a.Why, a.Use)
	case cmd == "mosca" && len(rest) == 3:
		var v [3]float64
		for i := range v {
			var err error
			if v[i], err = strconv.ParseFloat(rest[i], 64); err != nil {
				return 2, err
			}
		}
		if gap := lq.Mosca(v[0], v[1], v[2]); gap > 0 {
			fmt.Printf("Act now: exposed for %g years.\n", gap)
		} else {
			fmt.Printf("Not yet exposed: %g years to spare.\n", -gap)
		}
	case cmd == "demo":
		if err := demo(); err != nil {
			return 1, err
		}
	default:
		fmt.Println("Lattice Quest", lq.Spec.Version)
		fmt.Print(help)
		if cmd != "" && cmd != "help" && cmd != "-h" && cmd != "--help" {
			return 2, nil
		}
	}
	return 0, nil
}

func main() {
	code, err := run(os.Args[1:])
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
	}
	os.Exit(code)
}
