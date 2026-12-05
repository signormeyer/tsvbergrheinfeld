(function (global) {
  "use strict";

  const STORAGE_KEY = "tsv_unlocked_roles_v1";

  const K = [
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2
  ];

  function rotr(n, x) {
    return (x >>> n) | (x << (32 - n));
  }

  function sha256JsBytes(bytes) {
    const l = bytes.length;
    const bitLenHi = Math.floor((l * 8) / 0x100000000);
    const bitLenLo = (l * 8) >>> 0;
    const paddedLen = Math.ceil((l + 9) / 64) * 64;
    const padded = new Uint8Array(paddedLen);
    padded.set(bytes);
    padded[l] = 0x80;
    const view = new DataView(padded.buffer);
    view.setUint32(paddedLen - 8, bitLenHi, false);
    view.setUint32(paddedLen - 4, bitLenLo, false);

    const H = [
      0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a,
      0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19
    ];
    const W = new Uint32Array(64);

    for (let offset = 0; offset < paddedLen; offset += 64) {
      for (let i = 0; i < 16; i++) {
        W[i] = view.getUint32(offset + i * 4, false);
      }
      for (let i = 16; i < 64; i++) {
        const s0 = rotr(7, W[i - 15]) ^ rotr(18, W[i - 15]) ^ (W[i - 15] >>> 3);
        const s1 = rotr(17, W[i - 2]) ^ rotr(19, W[i - 2]) ^ (W[i - 2] >>> 10);
        W[i] = (W[i - 16] + s0 + W[i - 7] + s1) >>> 0;
      }

      let a = H[0];
      let b = H[1];
      let c = H[2];
      let d = H[3];
      let e = H[4];
      let f = H[5];
      let g = H[6];
      let h = H[7];

      for (let i = 0; i < 64; i++) {
        const S1 = rotr(6, e) ^ rotr(11, e) ^ rotr(25, e);
        const ch = (e & f) ^ ((~e) & g);
        const temp1 = (h + S1 + ch + K[i] + W[i]) >>> 0;
        const S0 = rotr(2, a) ^ rotr(13, a) ^ rotr(22, a);
        const maj = (a & b) ^ (a & c) ^ (b & c);
        const temp2 = (S0 + maj) >>> 0;

        h = g;
        g = f;
        f = e;
        e = (d + temp1) >>> 0;
        d = c;
        c = b;
        b = a;
        a = (temp1 + temp2) >>> 0;
      }

      H[0] = (H[0] + a) >>> 0;
      H[1] = (H[1] + b) >>> 0;
      H[2] = (H[2] + c) >>> 0;
      H[3] = (H[3] + d) >>> 0;
      H[4] = (H[4] + e) >>> 0;
      H[5] = (H[5] + f) >>> 0;
      H[6] = (H[6] + g) >>> 0;
      H[7] = (H[7] + h) >>> 0;
    }

    return H.map(function (word) {
      return word.toString(16).padStart(8, "0");
    }).join("");
  }

  function bytesToHex(buffer) {
    const arr = new Uint8Array(buffer);
    let out = "";
    for (let i = 0; i < arr.length; i++) {
      out += arr[i].toString(16).padStart(2, "0");
    }
    return out;
  }

  async function sha256Hex(str) {
    const bytes = new TextEncoder().encode(String(str));
    if (global.crypto && global.crypto.subtle && typeof global.crypto.subtle.digest === "function") {
      try {
        const digest = await global.crypto.subtle.digest("SHA-256", bytes);
        return bytesToHex(digest);
      } catch (_) {
        // Fallback auf reine JS-Implementierung
      }
    }
    return sha256JsBytes(bytes);
  }

  function generateSalt() {
    const bytes = new Uint8Array(8);
    if (global.crypto && typeof global.crypto.getRandomValues === "function") {
      global.crypto.getRandomValues(bytes);
    } else {
      for (let i = 0; i < bytes.length; i++) {
        bytes[i] = Math.floor(Math.random() * 256);
      }
    }
    return bytesToHex(bytes);
  }

  function hashRolePassword(salt, password) {
    return sha256Hex(String(salt) + ":" + String(password));
  }

  function getUnlockedMap() {
    try {
      const raw = global.sessionStorage.getItem(STORAGE_KEY);
      if (!raw) return {};
      const parsed = JSON.parse(raw);
      return parsed && typeof parsed === "object" ? parsed : {};
    } catch (_) {
      return {};
    }
  }

  function setUnlockedMap(map) {
    try {
      global.sessionStorage.setItem(STORAGE_KEY, JSON.stringify(map));
    } catch (_) {}
  }

  function isRoleUnlocked(role) {
    if (!role || !role.id || !role.passwordHash) return true;
    const map = getUnlockedMap();
    return map[role.id] === role.passwordHash;
  }

  async function unlockRole(role, password) {
    if (!role || !role.id || !role.salt || !role.passwordHash) {
      return true;
    }
    const hash = await hashRolePassword(role.salt, password);
    if (hash === role.passwordHash) {
      const map = getUnlockedMap();
      map[role.id] = role.passwordHash;
      setUnlockedMap(map);
      return true;
    }
    return false;
  }

  function clearUnlockedRoles() {
    try {
      global.sessionStorage.removeItem(STORAGE_KEY);
    } catch (_) {}
  }

  function hasAnyUnlockedRoles() {
    return Object.keys(getUnlockedMap()).length > 0;
  }

  function encodeRelativePath(path) {
    return String(path || "")
      .trim()
      .split("/")
      .filter(Boolean)
      .map(function (segment) {
        return encodeURIComponent(segment);
      })
      .join("/");
  }

  function isPdfPath(path) {
    return /\.pdf$/i.test(String(path || "").trim());
  }

  global.NavigatorAuth = {
    sha256Hex: sha256Hex,
    sha256JsHex: function (str) {
      return sha256JsBytes(new TextEncoder().encode(String(str)));
    },
    generateSalt: generateSalt,
    hashRolePassword: hashRolePassword,
    getUnlockedMap: getUnlockedMap,
    isRoleUnlocked: isRoleUnlocked,
    unlockRole: unlockRole,
    clearUnlockedRoles: clearUnlockedRoles,
    hasAnyUnlockedRoles: hasAnyUnlockedRoles,
    encodeRelativePath: encodeRelativePath,
    isPdfPath: isPdfPath
  };
})(window);
