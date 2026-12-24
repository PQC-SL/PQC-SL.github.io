<?php
declare(strict_types=1);

namespace LatticeQuest;

/** Toy maths for teaching, not security. Every port must reproduce spec/vectors.json. */
final class LatticeQuest
{
    private const SKEW = [[0, 0], [1, 0], [1, 1], [2, 1], [2, 2], [3, 2]];
    private static ?array $spec = null;

    /** The shared content that every port ships. */
    public static function spec(): array
    {
        return self::$spec ??= json_decode(file_get_contents(__DIR__ . '/spec.json'), true, 512, JSON_THROW_ON_ERROR);
    }

    /** Closest-vector puzzle. Level 0 gives the good (private) basis; 1-5 skew it. */
    public static function puzzle(int $seed, int $level): array
    {
        if ($level < 0 || $level > 5) {
            throw new \InvalidArgumentException('level must be 0 to 5');
        }
        $r = new Rng($seed ^ Rng::mul($level, 0x9e3779b1));
        $u = 4 + $r->int(3);
        $v = 4 + $r->int(3);
        $s1 = $r->int(3) - 1;
        $s2 = $r->int(3) - 1;
        $sign = 2 * $r->int(2) - 1;
        [$k, $m] = [self::SKEW[$level][0] * $sign, self::SKEW[$level][1] * $sign];
        $b1 = [$u + $k * $s2, $s1 + $k * $v];
        $b2 = [$s2 + $m * $b1[0], $v + $m * $b1[1]];
        $x = $r->int(5) - 2;
        $y = $r->int(5) - 2;
        if ($x === 0 && $y === 0) {
            $x = 2;
        }
        $e0 = $r->int(3) - 1;
        $e1 = $r->int(3) - 1;
        $point = [$x * $u + $y * $s2, $x * $s1 + $y * $v];
        [$a, $b] = [$x * (1 + $k * $m) - $y * $m, $y - $x * $k];
        return [
            'seed' => $seed & 0xffffffff, 'level' => $level, 'good' => [[$u, $s1], [$s2, $v]], 'basis' => [$b1, $b2],
            'target' => [$point[0] + $e0, $point[1] + $e1], 'point' => $point,
            'solution' => [$a, $b], 'par' => abs($a) + abs($b),
        ];
    }

    /** The puzzle everyone gets on a date ("YYYY-MM-DD"), in every language. */
    public static function daily(string $date): array
    {
        if (!preg_match('/^\d{4}-\d{2}-\d{2}$/D', $date)) {
            throw new \InvalidArgumentException('date must be YYYY-MM-DD');
        }
        return self::puzzle((int) str_replace('-', '', $date), 3);
    }

    public static function walk(array $p, int $a, int $b): array
    {
        [$f, $g] = $p['basis'];
        $at = [$a * $f[0] + $b * $g[0], $a * $f[1] + $b * $g[1]];
        $d = ($at[0] - $p['target'][0]) ** 2 + ($at[1] - $p['target'][1]) ** 2;
        return ['at' => $at, 'distance2' => $d, 'solved' => $at === $p['point']];
    }

    /** Toy learning-with-errors key: b = A*s + e (mod q). */
    public static function keygen(Rng $rng, int $n = 4, int $q = 97, int $m = 12, int $noise = 1): array
    {
        $draw = function () use ($rng, $n, $q): array {
            $v = [];
            for ($i = 0; $i < $n; $i++) {
                $v[] = $rng->int($q);
            }
            return $v;
        };
        $key = ['q' => $q, 's' => $draw(), 'A' => [], 'b' => []];
        for ($i = 0; $i < $m; $i++) {
            $row = $draw();
            $e = $rng->int(2 * $noise + 1) - $noise;
            $key['A'][] = $row;
            $key['b'][] = self::mod(self::dot($row, $key['s']) + $e, $q);
        }
        return $key;
    }

    public static function encryptBit(Rng $rng, array $key, int $bit): array
    {
        $q = $key['q'];
        $u = array_fill(0, count($key['A'][0]), 0);
        $v = $bit ? intdiv($q, 2) : 0;
        foreach ($key['A'] as $i => $row) {
            if ($rng->int(2) === 0) {
                continue;
            }
            $u = array_map(fn($x, $y) => ($x + $y) % $q, $u, $row);
            $v = ($v + $key['b'][$i]) % $q;
        }
        return ['u' => $u, 'v' => $v];
    }

    public static function decryptBit(array $key, array $ct): array
    {
        $q = $key['q'];
        $raw = self::mod($ct['v'] - self::dot($ct['u'], $key['s']), $q);
        return ['raw' => $raw, 'bit' => 4 * $raw > $q && 4 * $raw < 3 * $q ? 1 : 0];
    }

    /** Years of exposure; above zero means act now. */
    public static function mosca(float $secrecy, float $migration, float $threat): float
    {
        return $secrecy + $migration - $threat;
    }

    public static function lookup(string $name): ?array
    {
        $key = strtolower(trim($name));
        foreach (self::spec()['algorithms'] as $a) {
            if ($a['id'] === $key || strtolower($a['name']) === $key) {
                return $a;
            }
        }
        return null;
    }

    /** Flags lines naming public-key algorithms due for replacement. A text match, not proof of use. */
    public static function scan(string $text): array
    {
        $out = [];
        foreach (preg_split('/\r?\n/', $text) as $i => $line) {
            $hybrid = preg_match('~' . self::spec()['hybrid'] . '~i', $line);
            foreach (self::spec()['rules'] as $r) {
                if (preg_match('~' . $r['pattern'] . '~i', $line) && !($r['hybridOk'] && $hybrid)) {
                    $out[] = ['line' => $i + 1, 'rule' => $r['id'], 'use' => self::lookup($r['algorithm'])['use']];
                }
            }
        }
        return $out;
    }

    private static function mod(int $a, int $q): int
    {
        return (($a % $q) + $q) % $q;
    }

    private static function dot(array $a, array $b): int
    {
        return array_sum(array_map(fn($x, $y) => $x * $y, $a, $b));
    }
}
