import { useCallback, useEffect, useRef, useState } from 'react';
import { subscribeAdminEvents, subscribeAdminEventStatus } from '../services/adminEvents';

export interface LiveDataOptions {
  /** Polling interval in ms. 0 disables auto-refresh. Default 15000. */
  intervalMs?: number;
  /** Disable fetching entirely (e.g. until an id is known). */
  enabled?: boolean;
  /** SSE topics (documents, users, audit, pipeline, settings) that trigger an instant refetch. */
  topics?: string[];
}

export interface LiveData<T> {
  data: T | null;
  error: string | null;
  /** True only for the very first load (no data yet). */
  loading: boolean;
  /** True during any fetch, including background polling and manual refresh. */
  refreshing: boolean;
  /** True while the SSE push channel is connected. */
  live: boolean;
  lastUpdated: Date | null;
  refresh: () => Promise<void>;
  /** Replace the cached data locally (optimistic updates). */
  setData: React.Dispatch<React.SetStateAction<T | null>>;
}

/**
 * Real-time data hook: fetch + visibility-aware polling + manual refresh.
 * - Aborts stale requests when deps change or the component unmounts.
 * - Pauses polling while the tab is hidden and refetches on focus.
 * - `fetcher` is re-run whenever `deps` change.
 */
export function useLiveData<T>(
  fetcher: (signal: AbortSignal) => Promise<T>,
  deps: unknown[],
  { intervalMs = 15000, enabled = true, topics }: LiveDataOptions = {},
): LiveData<T> {
  const [live, setLive] = useState(false);
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [lastUpdated, setLastUpdated] = useState<Date | null>(null);

  const fetcherRef = useRef(fetcher);
  fetcherRef.current = fetcher;
  const controllerRef = useRef<AbortController | null>(null);
  const seqRef = useRef(0);

  const run = useCallback(async () => {
    controllerRef.current?.abort();
    const controller = new AbortController();
    controllerRef.current = controller;
    const seq = ++seqRef.current;
    setRefreshing(true);
    try {
      const result = await fetcherRef.current(controller.signal);
      if (seq !== seqRef.current) return;
      setData(result);
      setError(null);
      setLastUpdated(new Date());
    } catch (e: any) {
      if (e?.name === 'AbortError' || seq !== seqRef.current) return;
      setError(e?.message || 'Failed to load data');
    } finally {
      if (seq === seqRef.current) {
        setLoading(false);
        setRefreshing(false);
      }
    }
  }, []);

  // Refetch whenever filters (deps) change.
  useEffect(() => {
    if (!enabled) return;
    run();
    return () => controllerRef.current?.abort();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [enabled, ...deps]);

  // SSE push: refetch (debounced) when a subscribed topic changes.
  const topicKey = topics ? topics.join(',') : '';
  useEffect(() => {
    if (!enabled || !topicKey) return;
    const wanted = topicKey.split(',');
    let debounce: ReturnType<typeof setTimeout> | undefined;
    const unsub = subscribeAdminEvents((changed) => {
      if (!changed.some((t) => wanted.includes(t))) return;
      if (debounce) clearTimeout(debounce);
      debounce = setTimeout(() => {
        if (!document.hidden) run();
      }, 300);
    });
    const unsubStatus = subscribeAdminEventStatus(setLive);
    return () => {
      if (debounce) clearTimeout(debounce);
      unsub();
      unsubStatus();
    };
  }, [enabled, topicKey, run]);

  // Polling + refetch on tab focus.
  useEffect(() => {
    if (!enabled) return;
    let timer: ReturnType<typeof setInterval> | undefined;
    const start = () => {
      if (intervalMs > 0 && !timer) timer = setInterval(run, intervalMs);
    };
    const stop = () => {
      if (timer) clearInterval(timer);
      timer = undefined;
    };
    const onVisibility = () => {
      if (document.hidden) stop();
      else {
        run();
        start();
      }
    };
    if (!document.hidden) start();
    document.addEventListener('visibilitychange', onVisibility);
    return () => {
      stop();
      document.removeEventListener('visibilitychange', onVisibility);
    };
  }, [enabled, intervalMs, run]);

  return { data, error, loading, refreshing, live, lastUpdated, refresh: run, setData };
}
