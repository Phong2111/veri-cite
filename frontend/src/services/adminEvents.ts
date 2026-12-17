/**
 * Shared Server-Sent Events connection to `/admin/events`.
 * One EventSource is shared by every mounted page; it opens on first
 * subscriber and closes when the last one leaves. EventSource reconnects
 * automatically on network errors.
 */
import {
  AUTH_EXPIRED_EVENT,
  AUTH_USER_UPDATED_EVENT,
  getAccessToken,
} from './authSession';

const API_BASE_URL = import.meta.env.VITE_API_URL || '/api/v1';

type Listener = (topics: string[]) => void;
type StatusListener = (connected: boolean) => void;

const listeners = new Set<Listener>();
const statusListeners = new Set<StatusListener>();
let source: EventSource | null = null;
let connected = false;

function setConnected(value: boolean) {
  if (connected === value) return;
  connected = value;
  statusListeners.forEach((l) => l(value));
}

function open() {
  if (source || typeof EventSource === 'undefined') return;
  const token = getAccessToken();
  if (!token) return;
  source = new EventSource(`${API_BASE_URL}/admin/events?token=${encodeURIComponent(token)}`);
  source.addEventListener('hello', () => setConnected(true));
  source.onopen = () => setConnected(true);
  source.onerror = () => setConnected(false);
  source.onmessage = (ev) => {
    try {
      const payload = JSON.parse(ev.data);
      const topics: string[] = Array.isArray(payload?.topics) ? payload.topics : [];
      listeners.forEach((l) => l(topics));
    } catch {
      /* ignore malformed frames / keep-alives */
    }
  };
}

function forceClose() {
  if (source) {
    source.close();
    source = null;
    setConnected(false);
  }
}

if (typeof window !== 'undefined') {
  window.addEventListener(AUTH_EXPIRED_EVENT, () => {
    forceClose();
  });
  window.addEventListener(AUTH_USER_UPDATED_EVENT, () => {
    if (listeners.size > 0 && !connected) {
      forceClose();
      open();
    }
  });
}

function closeIfIdle() {
  if (listeners.size === 0 && source) {
    source.close();
    source = null;
    setConnected(false);
  }
}

export function subscribeAdminEvents(listener: Listener): () => void {
  listeners.add(listener);
  open();
  return () => {
    listeners.delete(listener);
    closeIfIdle();
  };
}

export function subscribeAdminEventStatus(listener: StatusListener): () => void {
  statusListeners.add(listener);
  listener(connected);
  return () => {
    statusListeners.delete(listener);
  };
}

export function isAdminEventsConnected(): boolean {
  return connected;
}
