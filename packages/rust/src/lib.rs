//! Lattice Quest core. Toy maths for teaching, not security.
//! Every port must reproduce `spec/vectors.json`.
use regex::{Regex, RegexBuilder};
use serde::Deserialize;
use std::sync::LazyLock;

#[derive(Debug, Deserialize)]
pub struct Algorithm {
    pub id: String,
    pub name: String,
    pub job: String,
    pub verdict: String,
    #[serde(rename = "use")]
    pub use_instead: String,
    pub why: String,
}

#[derive(Debug, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct Rule {
    pub id: String,
    pub algorithm: String,
    pub hybrid_ok: bool,
    pub pattern: String,
}

#[derive(Debug, Deserialize)]
pub struct Spec {
    pub version: String,
    pub checked: String,
    pub hybrid: String,
    pub algorithms: Vec<Algorithm>,
    pub rules: Vec<Rule>,
}

/// The shared content that every port ships.
pub static SPEC: LazyLock<Spec> =
    LazyLock::new(|| serde_json::from_str(include_str!("spec.json")).expect("bundled spec"));

fn re(p: &str) -> Regex {
    RegexBuilder::new(p).case_insensitive(true).build().expect("bundled pattern")
}
static HYBRID: LazyLock<Regex> = LazyLock::new(|| re(&SPEC.hybrid));
static RULES: LazyLock<Vec<Regex>> = LazyLock::new(|| SPEC.rules.iter().map(|r| re(&r.pattern)).collect());

/// mulberry32. Predictable on purpose; never use it for keys.
pub struct Rng(u32);

impl Rng {
    pub fn new(seed: u32) -> Self {
        Rng(seed)
    }
    pub fn next_u32(&mut self) -> u32 {
        self.0 = self.0.wrapping_add(0x6d2b79f5);
        let mut t = self.0;
        t = (t ^ (t >> 15)).wrapping_mul(t | 1);
        t ^= t.wrapping_add((t ^ (t >> 7)).wrapping_mul(t | 61));
        t ^ (t >> 14)
    }
    pub fn int(&mut self, n: u32) -> i64 {
        i64::from(self.next_u32() % n)
    }
}

pub type Vec2 = [i64; 2];

#[derive(Debug, Clone, PartialEq, Eq, Deserialize)]
pub struct Puzzle {
    pub seed: u32,
    pub level: usize,
    pub good: [Vec2; 2],
    pub basis: [Vec2; 2],
    pub target: Vec2,
    pub point: Vec2,
    pub solution: Vec2,
    pub par: i64,
}

const SKEW: [Vec2; 6] = [[0, 0], [1, 0], [1, 1], [2, 1], [2, 2], [3, 2]];

/// Closest-vector puzzle. Level 0 gives the good (private) basis; 1-5 skew it. `None` above 5.
pub fn puzzle(seed: u32, level: usize) -> Option<Puzzle> {
    let [k, m] = *SKEW.get(level)?;
    let mut r = Rng::new(seed ^ (level as u32).wrapping_mul(0x9e3779b1));
    let (u, v) = (4 + r.int(3), 4 + r.int(3));
    let (s1, s2) = (r.int(3) - 1, r.int(3) - 1);
    let sign = 2 * r.int(2) - 1;
    let (k, m) = (k * sign, m * sign);
    let b1 = [u + k * s2, s1 + k * v];
    let b2 = [s2 + m * b1[0], v + m * b1[1]];
    let (mut x, y) = (r.int(5) - 2, r.int(5) - 2);
    if x == 0 && y == 0 {
        x = 2;
    }
    let e = [r.int(3) - 1, r.int(3) - 1];
    let point = [x * u + y * s2, x * s1 + y * v];
    let (a, b) = (x * (1 + k * m) - y * m, y - x * k);
    Some(Puzzle {
        seed,
        level,
        good: [[u, s1], [s2, v]],
        basis: [b1, b2],
        target: [point[0] + e[0], point[1] + e[1]],
        point,
        solution: [a, b],
        par: a.abs() + b.abs(),
    })
}

/// The puzzle everyone gets on a date ("YYYY-MM-DD"), in every language.
pub fn daily(date: &str) -> Option<Puzzle> {
    let b = date.as_bytes();
    let ok = b.len() == 10 && b.iter().enumerate().all(|(i, c)| if i == 4 || i == 7 { *c == b'-' } else { c.is_ascii_digit() });
    if !ok {
        return None;
    }
    puzzle(date.replace('-', "").parse().ok()?, 3)
}

pub struct Step {
    pub at: Vec2,
    pub distance2: i64,
    pub solved: bool,
}

impl Puzzle {
    pub fn walk(&self, a: i64, b: i64) -> Step {
        let [f, g] = self.basis;
        let at = [a * f[0] + b * g[0], a * f[1] + b * g[1]];
        let (dx, dy) = (at[0] - self.target[0], at[1] - self.target[1]);
        Step { at, distance2: dx * dx + dy * dy, solved: at == self.point }
    }
}

/// Toy learning-with-errors key: b = A*s + e (mod q).
#[derive(Debug, PartialEq, Deserialize)]
pub struct ToyKey {
    pub q: i64,
    pub s: Vec<i64>,
    #[serde(rename = "A")]
    pub a: Vec<Vec<i64>>,
    pub b: Vec<i64>,
}

fn dot(a: &[i64], b: &[i64]) -> i64 {
    a.iter().zip(b).map(|(x, y)| x * y).sum()
}

/// The usual teaching size is n=4, q=97, m=12, noise=1.
pub fn keygen(r: &mut Rng, n: usize, q: u32, m: usize, noise: u32) -> ToyKey {
    let qi = i64::from(q);
    let s: Vec<i64> = (0..n).map(|_| r.int(q)).collect();
    let (mut a, mut b) = (vec![], vec![]);
    for _ in 0..m {
        let row: Vec<i64> = (0..n).map(|_| r.int(q)).collect();
        let e = r.int(2 * noise + 1) - i64::from(noise);
        b.push((dot(&row, &s) + e).rem_euclid(qi));
        a.push(row);
    }
    ToyKey { q: qi, s, a, b }
}

impl ToyKey {
    pub fn encrypt_bit(&self, r: &mut Rng, bit: bool) -> (Vec<i64>, i64) {
        let mut u = vec![0; self.s.len()];
        let mut v = if bit { self.q / 2 } else { 0 };
        for (row, b) in self.a.iter().zip(&self.b) {
            if r.int(2) == 1 {
                u.iter_mut().zip(row).for_each(|(x, y)| *x = (*x + y) % self.q);
                v = (v + b) % self.q;
            }
        }
        (u, v)
    }
    /// Returns the raw dial position and the decoded bit.
    pub fn decrypt_bit(&self, ct: &(Vec<i64>, i64)) -> (i64, bool) {
        let raw = (ct.1 - dot(&ct.0, &self.s)).rem_euclid(self.q);
        (raw, 4 * raw > self.q && 4 * raw < 3 * self.q)
    }
}

/// Years of exposure; above zero means act now.
pub fn mosca(secrecy: f64, migration: f64, threat: f64) -> f64 {
    secrecy + migration - threat
}

pub fn lookup(name: &str) -> Option<&'static Algorithm> {
    let key = name.trim().to_lowercase();
    SPEC.algorithms.iter().find(|a| a.id == key || a.name.to_lowercase() == key)
}

#[derive(Debug)]
pub struct Hit {
    pub line: usize,
    pub rule: &'static str,
    pub use_instead: &'static str,
}

/// Flags lines naming public-key algorithms due for replacement. A text match, not proof of use.
pub fn scan(text: &str) -> Vec<Hit> {
    let mut out = vec![];
    for (i, line) in text.lines().enumerate() {
        let hybrid = HYBRID.is_match(line);
        for (r, rx) in SPEC.rules.iter().zip(RULES.iter()) {
            if rx.is_match(line) && !(r.hybrid_ok && hybrid) {
                out.push(Hit { line: i + 1, rule: &r.id, use_instead: lookup(&r.algorithm).map_or("", |a| &a.use_instead) });
            }
        }
    }
    out
}
