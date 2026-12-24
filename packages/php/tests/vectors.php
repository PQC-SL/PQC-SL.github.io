<?php
declare(strict_types=1);
require __DIR__ . '/../src/Rng.php';
require __DIR__ . '/../src/LatticeQuest.php';
use LatticeQuest\{LatticeQuest as LQ, Rng};

$V = json_decode(file_get_contents(__DIR__ . '/../../../spec/vectors.json'), true);
$n = 0;
$same = function ($want, $got, string $what) use (&$n): void {
    $n++;
    if ($want !== $got) { fwrite(STDERR, "FAIL $what\n" . json_encode([$want, $got]) . "\n"); exit(1); }
};
$r = new Rng($V['rng']['seed']);
foreach ($V['rng']['out'] as $w) $same($w, $r->next(), 'rng');
foreach ($V['puzzles'] as $p) $same($p, LQ::puzzle($p['seed'], $p['level']), 'puzzle');
$same($V['daily']['puzzle'], LQ::daily($V['daily']['date']), 'daily');
foreach ($V['scan'] as $s) $same($s['hits'], array_map(fn($h) => [$h['line'], $h['rule']], LQ::scan($s['text'])), $s['text']);
$r = new Rng($V['lwe']['seed']);
$k = LQ::keygen($r);
$same($V['lwe']['key'], $k, 'key');
foreach ($V['lwe']['bits'] as $i => $b) {
    $d = LQ::decryptBit($k, LQ::encryptBit($r, $k, $b));
    $same([$V['lwe']['raw'][$i], $b], [$d['raw'], $d['bit']], 'lwe');
}
echo "ok, $n checks\n";
