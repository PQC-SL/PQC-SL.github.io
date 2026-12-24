require "minitest/autorun"
require_relative "../lib/latticequest"

class VectorsTest < Minitest::Test
  LQ = LatticeQuest
  V = JSON.parse(File.read(File.join(__dir__, "../../../spec/vectors.json")))

  def test_all
    r = LQ::Rng.new(V["rng"]["seed"])
    assert_equal V["rng"]["out"], V["rng"]["out"].map { r.next }
    V["puzzles"].each { |p| assert_equal p, LQ.puzzle(p["seed"], p["level"]); assert LQ.walk(p, *p["solution"])[:solved] }
    assert_equal V["daily"]["puzzle"], LQ.daily(V["daily"]["date"])
    V["scan"].each { |s| assert_equal s["hits"], LQ.scan(s["text"]).map { |h| [h[:line], h[:rule]] }, s["text"] }
    l = V["lwe"]
    r = LQ::Rng.new(l["seed"])
    k = LQ.keygen(r)
    assert_equal l["key"], k
    out = l["bits"].map { |b| LQ.decrypt_bit(k, LQ.encrypt_bit(r, k, b)) }
    assert_equal l["raw"], out.map { |o| o[:raw] }
    assert_equal l["bits"], out.map { |o| o[:bit] }
  end
end
