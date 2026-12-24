export type Vec = [number, number];
export interface Algorithm { id: string; name: string; job: string; verdict: 'replace' | 'keep' | 'target'; use: string; why: string }
export interface Rule { id: string; algorithm: string; hybridOk: boolean; pattern: string }
export const spec: { name: string; version: string; checked: string; hybrid: string; algorithms: Algorithm[]; rules: Rule[] };
export class Rng { constructor(seed: number); state: number; next(): number; int(n: number): number }
export interface Puzzle { seed: number; level: number; good: [Vec, Vec]; basis: [Vec, Vec]; target: Vec; point: Vec; solution: Vec; par: number }
export function puzzle(seed: number, level: number): Puzzle;
export function daily(date: string): Puzzle;
export function walk(p: Puzzle, a: number, b: number): { at: Vec; distance2: number; solved: boolean };
export interface ToyKey { q: number; s: number[]; A: number[][]; b: number[] }
export function keygen(rng: Rng, opts?: { n?: number; q?: number; m?: number; noise?: number }): ToyKey;
export function encryptBit(rng: Rng, key: Pick<ToyKey, 'q' | 'A' | 'b'>, bit: number): { u: number[]; v: number };
export function decryptBit(key: Pick<ToyKey, 'q' | 's'>, ct: { u: number[]; v: number }): { raw: number; bit: 0 | 1 };
export function mosca(secrecy: number, migration: number, threat: number): { atRisk: boolean; gap: number };
export function lookup(name: string): Algorithm | null;
export function scan(text: string): { line: number; rule: string; use: string }[];
