<?php
declare(strict_types=1);

namespace LatticeQuest;

/** mulberry32. Predictable on purpose; never use it for keys. */
final class Rng
{
    private int $state;

    public function __construct(int $seed)
    {
        $this->state = $seed & 0xffffffff;
    }

    /** 32-bit multiply without overflowing PHP's 64-bit integers. */
    public static function mul(int $a, int $b): int
    {
        $a &= 0xffffffff;
        $b &= 0xffffffff;
        return ((($a >> 16) * $b & 0xffff) << 16) + ($a & 0xffff) * $b & 0xffffffff;
    }

    public function next(): int
    {
        $t = $this->state = ($this->state + 0x6d2b79f5) & 0xffffffff;
        $t = self::mul($t ^ ($t >> 15), $t | 1);
        $t ^= ($t + self::mul($t ^ ($t >> 7), $t | 61)) & 0xffffffff;
        return $t ^ ($t >> 14);
    }

    public function int(int $n): int
    {
        return $this->next() % $n;
    }
}
