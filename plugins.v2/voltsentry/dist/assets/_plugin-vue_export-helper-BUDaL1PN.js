const __mfPromiseGlobalKey = "__mf_init__virtual:mf:__mfe_internal__VoltSentry__mf_owner__98069322400070__mf_v__runtimeInit__mf_v__.js__";
let __mfPromiseState = globalThis[__mfPromiseGlobalKey];
if (!__mfPromiseState) {
  let initResolve, initReject;
  const initPromise = new Promise((re, rj) => {
    initResolve = re;
    initReject = rj;
  });
  __mfPromiseState = globalThis[__mfPromiseGlobalKey] = {
    initPromise,
    initResolve,
    initReject,
  };
  
}
const initPromise = __mfPromiseState.initPromise;

    
const __mfCacheGlobalKey = "__mf_module_cache__";
globalThis[__mfCacheGlobalKey] ||= { share: {}, remote: {} };
globalThis[__mfCacheGlobalKey].share ||= {};
globalThis[__mfCacheGlobalKey].remote ||= {};
const __mfModuleCache = globalThis[__mfCacheGlobalKey];
const __mfTrackPendingShareLoad = (promise) => {
  const pendingShareLoads = (__mfModuleCache.pendingShareLoads ||= []);
  pendingShareLoads.push(promise);
  const cleanup = () => {
    const index = pendingShareLoads.indexOf(promise);
    if (index !== -1) pendingShareLoads.splice(index, 1);
  };
  void promise.then(cleanup, cleanup);
  return promise;
};
for (const __mfShareKey of Object.keys(__mfModuleCache.share)) {
  if (__mfShareKey.startsWith("default:")) {
    const __mfLegacyShareKey = __mfShareKey.slice("default:".length);
    if (__mfModuleCache.share[__mfLegacyShareKey] === undefined) {
      __mfModuleCache.share[__mfLegacyShareKey] = __mfModuleCache.share[__mfShareKey];
    }
  } else if (!__mfShareKey.includes(":")) {
    const __mfDefaultShareKey = "default:" + __mfShareKey;
    if (__mfModuleCache.share[__mfDefaultShareKey] === undefined) {
      __mfModuleCache.share[__mfDefaultShareKey] = __mfModuleCache.share[__mfShareKey];
    }
  }
}
          const __mfReadSharedCache = (cache, descriptor) => {
            const value = cache[descriptor.canonical];
            if (value !== undefined) return value;
            const aliases = descriptor.aliases || [];
            for (const alias of aliases) {
              if (!Object.prototype.hasOwnProperty.call(cache, alias)) continue;
              const aliasValue = cache[alias];
              if (aliasValue !== undefined) {
                cache[descriptor.canonical] = aliasValue;
                return aliasValue;
              }
            }
            return undefined;
          };
          const __mfSharedCacheListenersKey = Symbol.for("module-federation.shared-cache-listeners");
          const __mfGetSharedCacheListeners = (cache) => {
            let listeners = cache[__mfSharedCacheListenersKey];
            if (listeners === undefined) {
              listeners = Object.create(null);
              Object.defineProperty(cache, __mfSharedCacheListenersKey, {
                value: listeners,
                enumerable: false,
                configurable: false,
                writable: false
              });
            }
            return listeners;
          };
          const __mfSubscribeSharedCache = (cache, descriptor, listener) => {
            const listeners = __mfGetSharedCacheListeners(cache);
            (listeners[descriptor.canonical] ||= new Set()).add(listener);
          };
    let __mf_0;
    let __mf_1;
    let __mf_2;
    let __mf_3;
    let __mf_4;
    let __mf_5;
    let __mf_6;
    let __mf_7;
    let __mf_8;
    let __mf_9;
    let __mf_10;
    let __mf_11;
    let __mf_12;
    let __mf_13;
    let __mf_14;
    let __mf_15;
    let __mf_16;
    let __mf_17;
    let __mf_18;
    let __mf_19;
    let __mf_20;
    const __mfApplyHostProvidedExports = (exportModule) => {
      __mf_0 = exportModule["createApp"];
      __mf_1 = exportModule["withModifiers"];
      __mf_2 = exportModule["ref"];
      __mf_3 = exportModule["unref"];
      __mf_4 = exportModule["normalizeClass"];
      __mf_5 = exportModule["normalizeStyle"];
      __mf_6 = exportModule["toDisplayString"];
      __mf_7 = exportModule["Fragment"];
      __mf_8 = exportModule["computed"];
      __mf_9 = exportModule["createBlock"];
      __mf_10 = exportModule["createCommentVNode"];
      __mf_11 = exportModule["createElementBlock"];
      __mf_12 = exportModule["createElementVNode"];
      __mf_13 = exportModule["createTextVNode"];
      __mf_14 = exportModule["createVNode"];
      __mf_15 = exportModule["onBeforeUnmount"];
      __mf_16 = exportModule["onMounted"];
      __mf_17 = exportModule["openBlock"];
      __mf_18 = exportModule["renderList"];
      __mf_19 = exportModule["resolveComponent"];
      __mf_20 = exportModule["withCtx"];
      exportModule.default ?? exportModule;
    };
    let exportModule = __mfReadSharedCache(__mfModuleCache.share, {"canonical":"default:vue@3.5.48","aliases":["vue@3.5.48"]});
    if (exportModule === undefined) {
      __mfSubscribeSharedCache(__mfModuleCache.share, {"canonical":"default:vue@3.5.48"}, (mod) => {
        exportModule = mod;
        __mfPromiseState.missingShares?.delete("vue");
        __mfApplyHostProvidedExports(mod);
      });
      __mfTrackPendingShareLoad(initPromise.then(() => {
        exportModule = __mfReadSharedCache(__mfModuleCache.share, {"canonical":"default:vue@3.5.48","aliases":["vue@3.5.48"]});
        // A share init() left to its dynamic import is normally bridged before that import runs;
        // bridge it here when this wrapper is reached another way.
        if (exportModule === undefined && typeof __mfPromiseState.loadLazyShares === "function") {
          return __mfPromiseState.loadLazyShares(["vue"]).then(() => {
            exportModule = __mfReadSharedCache(__mfModuleCache.share, {"canonical":"default:vue@3.5.48","aliases":["vue@3.5.48"]});
          });
        }
      }).then(() => {
        if (exportModule === undefined) {
          // get() can miss this rejection, since a settled load leaves pendingShareLoads. Keep the name for it.
          (__mfPromiseState.missingShares ||= new Set()).add("vue");
          throw new Error("[Module Federation] Shared module vue was imported before federation bootstrap finished.");
        }
        __mfApplyHostProvidedExports(exportModule);
      }));
    } else {
      __mfApplyHostProvidedExports(exportModule);
    }

const DEFAULTS = {
  enabled: false, nut_host: '127.0.0.1', nut_port: 3493, ups_name: '', ups_display_name: '',
  poll_interval_seconds: 15, notify_enabled: true, notify_on_status_change: true,
  low_battery_threshold: 20, notify_thresholds: '30,20,15', notify_cooldown_seconds: 300,
  notify_repeat_minutes: 30, data_retention_days: 30, page_refresh_seconds: 15, chart_metrics: 'battery.charge,ups.load',
};

function formatTime(value) {
  if (!value) return '—'
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? '—' : date.toLocaleString('zh-CN', { hour12: false })
}

function numberValue(value) {
  if (value === null || value === undefined || value === '') return null
  const number = Number(value);
  return Number.isFinite(number) ? number : null
}

function metric(value, unit = '') {
  const number = numberValue(value);
  return number === null ? '--' : `${Number(number.toFixed(1))}${unit}`
}

function shortTime(value) {
  if (!value) return '--'
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return '--'
  const pad = number => String(number).padStart(2, '0');
  return `${pad(date.getMonth() + 1)}-${pad(date.getDate())} ${pad(date.getHours())}:${pad(date.getMinutes())}`
}

function runtime(value) {
  const seconds = numberValue(value);
  if (seconds === null || seconds < 0) return '--'
  return `${Math.floor(seconds / 3600)} 小时 ${Math.floor(seconds % 3600 / 60)} 分`
}

function errorText(error) {
  const status = error?.response?.status || error?.status;
  return status ? `请求失败（HTTP ${status}）` : '请求失败，请检查连接后重试'
}

function trendSegments(samples, key, min = 0, max = 100) {
  const times = samples.map(sample => new Date(sample.created_at).getTime()).filter(Number.isFinite);
  if (!times.length) return []
  const start = Math.min(...times);
  const duration = Math.max(...times) - start || 1;
  const segments = [];
  let points = [];
  for (const sample of samples) {
    const number = numberValue(sample.values && key in sample.values ? sample.values[key] : sample[key]);
    const timestamp = new Date(sample.created_at).getTime();
    if (!sample.connected || number === null || !Number.isFinite(timestamp)) {
      if (points.length) segments.push(points.join(' '));
      points = [];
      continue
    }
    const span = max - min || 1;
    const ratio = ((number - min) / span) * 100;
    points.push(`${40 + (timestamp - start) / duration * 920},${180 - Math.min(100, Math.max(0, ratio)) * 1.5}`);
  }
  if (points.length) segments.push(points.join(' '));
  return segments
}

const _export_sfc = (sfc, props) => {
  const target = sfc.__vccOpts || sfc;
  for (const [key, val] of props) {
    target[key] = val;
  }
  return target;
};

export { __mf_5 as A, formatTime as B, DEFAULTS as D, __mf_0 as _, _export_sfc as a, __mf_2 as b, __mf_8 as c, __mf_16 as d, __mf_19 as e, __mf_17 as f, __mf_11 as g, __mf_1 as h, __mf_12 as i, __mf_14 as j, __mf_20 as k, __mf_13 as l, __mf_7 as m, __mf_18 as n, __mf_6 as o, __mf_9 as p, __mf_10 as q, __mf_4 as r, errorText as s, numberValue as t, metric as u, runtime as v, trendSegments as w, shortTime as x, __mf_15 as y, __mf_3 as z };
