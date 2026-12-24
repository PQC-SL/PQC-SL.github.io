use latticequest::*;
use serde_json::Value;

#[test]
fn shared_vectors() {
    let Ok(raw) = std::fs::read_to_string("../../spec/vectors.json") else { return };
    let v: Value = serde_json::from_str(&raw).unwrap();
    let seed = |x: &Value| x["seed"].as_u64().unwrap() as u32;
    let mut r = Rng::new(seed(&v["rng"]));
    for w in v["rng"]["out"].as_array().unwrap() {
        assert_eq!(u64::from(r.next_u32()), w.as_u64().unwrap());
    }
    let ps: Vec<Puzzle> = serde_json::from_value(v["puzzles"].clone()).unwrap();
    assert!(!ps.is_empty());
    for p in ps {
        assert!(p.walk(p.solution[0], p.solution[1]).solved);
        assert_eq!(puzzle(p.seed, p.level).unwrap(), p);
    }
    let d: Puzzle = serde_json::from_value(v["daily"]["puzzle"].clone()).unwrap();
    assert_eq!(daily(v["daily"]["date"].as_str().unwrap()).unwrap(), d);
    let l = &v["lwe"];
    let mut r = Rng::new(seed(l));
    let k = keygen(&mut r, 4, 97, 12, 1);
    assert_eq!(k, serde_json::from_value(l["key"].clone()).unwrap());
    for (b, raw) in l["bits"].as_array().unwrap().iter().zip(l["raw"].as_array().unwrap()) {
        let bit = b == 1;
        let ct = k.encrypt_bit(&mut r, bit);
        assert_eq!(k.decrypt_bit(&ct), (raw.as_i64().unwrap(), bit));
    }
    for s in v["scan"].as_array().unwrap() {
        let got: Vec<Value> = scan(s["text"].as_str().unwrap()).iter().map(|h| serde_json::json!([h.line, h.rule])).collect();
        assert_eq!(Value::from(got), s["hits"], "{}", s["text"]);
    }
}
