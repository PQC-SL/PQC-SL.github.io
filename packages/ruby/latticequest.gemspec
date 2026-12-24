Gem::Specification.new do |s|
  s.name = "latticequest"
  s.version = "0.1.0"
  s.summary = "Learn post-quantum cryptography by playing"
  s.description = "Lattice puzzles, toy LWE and a scanner for algorithms due for replacement by ML-KEM and ML-DSA."
  s.authors = ["Ashen Wijesingha"]
  s.license = "MIT"
  s.homepage = "https://github.com/AshenWijesingha/latticequest"
  s.required_ruby_version = ">= 3.0"
  s.files = Dir["lib/**/*", "exe/*", "README.md", "LICENSE"]
  s.bindir = "exe"
  s.executables = ["latticequest"]
  s.metadata = { "rubygems_mfa_required" => "true" }
end
