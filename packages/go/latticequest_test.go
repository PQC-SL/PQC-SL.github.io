package latticequest

import (
	"encoding/json"
	"os"
	"reflect"
	"testing"
)

func TestVectors(t *testing.T) {
	raw, err := os.ReadFile("../../spec/vectors.json")
	if err != nil {
		t.Skip("vectors are only in the repository")
	}
	var v struct {
		Rng struct {
			Seed uint32
			Out  []uint32
		}
		Puzzles []Puzzle
		Daily   struct {
			Date   string
			Puzzle Puzzle
		}
		Lwe struct {
			Seed uint32
			Key  ToyKey
			Bits []int
			Raw  []int
		}
		Scan []struct {
			Text string
			Hits [][2]any
		}
	}
	if err := json.Unmarshal(raw, &v); err != nil {
		t.Fatal(err)
	}
	r := NewRng(v.Rng.Seed)
	for _, w := range v.Rng.Out {
		if g := r.Next(); g != w {
			t.Fatalf("rng %d != %d", g, w)
		}
	}
	if len(v.Puzzles) == 0 {
		t.Fatal("no puzzles")
	}
	for _, w := range v.Puzzles {
		g, _ := NewPuzzle(w.Seed, w.Level)
		if g != w {
			t.Fatalf("%+v != %+v", g, w)
		}
	}
	if g, _ := Daily(v.Daily.Date); g != v.Daily.Puzzle {
		t.Fatal("daily")
	}
	r = NewRng(v.Lwe.Seed)
	k := Keygen(r, 4, 97, 12, 1)
	if !reflect.DeepEqual(k, v.Lwe.Key) {
		t.Fatal("key")
	}
	for i, b := range v.Lwe.Bits {
		if raw, bit := k.DecryptBit(k.EncryptBit(r, b)); raw != v.Lwe.Raw[i] || bit != b {
			t.Fatal("lwe", i)
		}
	}
	for _, s := range v.Scan {
		hits := Scan(s.Text)
		if len(hits) != len(s.Hits) {
			t.Fatal(s.Text, hits)
		}
		for i, h := range hits {
			if float64(h.Line) != s.Hits[i][0] || h.Rule != s.Hits[i][1] {
				t.Fatal(s.Text, h)
			}
		}
	}
}
