/** useData.ts — cached data loading for screens: one request per key, shared and remembered for the session.
 *  Plain English: going back to a page is instant because its answers are kept; two parts asking the same thing share one request.
 *  Links: src/api.ts */
import { useEffect, useState } from "react";

const cache = new Map<string, unknown>();
const inflight = new Map<string, Promise<unknown>>();

/** Starts (or joins) a request and remembers the answer; failed requests are forgotten so they can be retried. */
export function load<T>(key: string, fn: () => Promise<T>): Promise<T> {
  if (cache.has(key)) return Promise.resolve(cache.get(key) as T);
  let p = inflight.get(key) as Promise<T> | undefined;
  if (!p) {
    p = fn().then((v) => { cache.set(key, v); inflight.delete(key); return v; }, (e) => { inflight.delete(key); throw e; });
    inflight.set(key, p);
  }
  return p;
}
/** Warm the cache ahead of navigation (used on hover of nav links). Errors are ignored here. */
export function prefetch<T>(key: string, fn: () => Promise<T>) { load(key, fn).catch(() => {}); }

export interface Data<T> { data: T | undefined; error: unknown; loading: boolean }
/** React hook over load(): returns cached data at once when present. Pass key = null to skip. */
export function useData<T>(key: string | null, fn: () => Promise<T>): Data<T> {
  const [state, setState] = useState<Data<T>>(() => ({ data: key && cache.has(key) ? cache.get(key) as T : undefined, error: undefined, loading: !!key && !cache.has(key) }));
  useEffect(() => {
    if (!key) { setState({ data: undefined, error: undefined, loading: false }); return; }
    if (cache.has(key)) { setState({ data: cache.get(key) as T, error: undefined, loading: false }); return; }
    let live = true;
    setState((s) => ({ data: s.data, error: undefined, loading: true }));
    load(key, fn).then((d) => live && setState({ data: d, error: undefined, loading: false }), (e) => live && setState({ data: undefined, error: e, loading: false }));
    return () => { live = false; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key]);
  return state;
}
