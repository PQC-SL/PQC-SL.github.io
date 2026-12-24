# frozen_string_literal: true

require "json"

# Toy maths for teaching, not security. Every port must reproduce spec/vectors.json.
module LatticeQuest
  SPEC = JSON.parse(File.read(File.join(__dir__, "spec.json"), encoding: "UTF-8")).freeze
  VERSION = SPEC["version"]
  MASK = 0xFFFFFFFF
  SKEW = [[0, 0], [1, 0], [1, 1], [2, 1], [2, 2], [3, 2]].freeze
  HYBRID = Regexp.new(SPEC["hybrid"], Regexp::IGNORECASE)
  RULES = SPEC["rules"].map { |r| [r, Regexp.new(r["pattern"], Regexp::IGNORECASE)] }.freeze

  # mulberry32. Predictable on purpose; never use it for keys.
  class Rng
    def initialize(seed) = @state = seed & MASK

    def next
      t = @state = (@state + 0x6d2b79f5) & MASK
      t = ((t ^ (t >> 15)) * (t | 1)) & MASK
      t ^= (t + (((t ^ (t >> 7)) * (t | 61)) & MASK)) & MASK
      t ^ (t >> 14)
    end

    def int(n) = self.next % n
  end

  module_function

  # Closest-vector puzzle. Level 0 gives the good (private) basis; 1-5 skew it.
  def puzzle(seed, level)
    raise ArgumentError, "level must be 0 to 5" unless (0..5).include?(level)

    r = Rng.new(seed ^ (level * 0x9e3779b1 & MASK))
    u, v = 4 + r.int(3), 4 + r.int(3)
    s1, s2 = r.int(3) - 1, r.int(3) - 1
    sign = r.int(2) * 2 - 1
    k, m = SKEW[level].map { |c| c * sign }
    b1 = [u + k * s2, s1 + k * v]
    b2 = [s2 + m * b1[0], v + m * b1[1]]
    x, y = r.int(5) - 2, r.int(5) - 2
    x = 2 if x.zero? && y.zero?
    e = [r.int(3) - 1, r.int(3) - 1]
    point = [x * u + y * s2, x * s1 + y * v]
    a, b = x * (1 + k * m) - y * m, y - x * k
    { "seed" => seed & MASK, "level" => level, "good" => [[u, s1], [s2, v]], "basis" => [b1, b2],
      "target" => [point[0] + e[0], point[1] + e[1]], "point" => point,
      "solution" => [a, b], "par" => a.abs + b.abs }
  end

  # The puzzle everyone gets on a date ("YYYY-MM-DD"), in every language.
  def daily(date)
    raise ArgumentError, "date must be YYYY-MM-DD" unless date.match?(/\A\d{4}-\d{2}-\d{2}\z/)

    puzzle(date.delete("-").to_i, 3)
  end

  def walk(p, a, b)
    f, g = p["basis"]
    at = [a * f[0] + b * g[0], a * f[1] + b * g[1]]
    { at: at, distance2: (at[0] - p["target"][0])**2 + (at[1] - p["target"][1])**2, solved: at == p["point"] }
  end

  def dot(a, b) = a.zip(b).sum { |x, y| x * y }

  # Toy learning-with-errors key: b = A*s + e (mod q).
  def keygen(rng, n: 4, q: 97, m: 12, noise: 1)
    s = Array.new(n) { rng.int(q) }
    rows = Array.new(m) do
      row = Array.new(n) { rng.int(q) }
      [row, (dot(row, s) + rng.int(2 * noise + 1) - noise) % q]
    end
    { "q" => q, "s" => s, "A" => rows.map(&:first), "b" => rows.map(&:last) }
  end

  def encrypt_bit(rng, key, bit)
    q = key["q"]
    u = [0] * key["A"][0].size
    v = bit == 1 ? q / 2 : 0
    key["A"].zip(key["b"]) do |row, b|
      next if rng.int(2).zero?

      u = u.zip(row).map { |x, y| (x + y) % q }
      v = (v + b) % q
    end
    { u: u, v: v }
  end

  def decrypt_bit(key, ct)
    q = key["q"]
    raw = (ct[:v] - dot(ct[:u], key["s"])) % q
    { raw: raw, bit: 4 * raw > q && 4 * raw < 3 * q ? 1 : 0 }
  end

  # Years of exposure; above zero means act now.
  def mosca(secrecy, migration, threat) = secrecy + migration - threat

  def lookup(name)
    key = name.strip.downcase
    SPEC["algorithms"].find { |a| a["id"] == key || a["name"].downcase == key }
  end

  # Flags lines naming public-key algorithms due for replacement. A text match, not proof of use.
  def scan(text)
    text.scrub.split(/\r?\n/, -1).each_with_index.flat_map do |line, i|
      hybrid = HYBRID.match?(line)
      RULES.select { |r, rx| rx.match?(line) && !(r["hybridOk"] && hybrid) }
           .map { |r, _| { line: i + 1, rule: r["id"], use: lookup(r["algorithm"])["use"] } }
    end
  end
end
