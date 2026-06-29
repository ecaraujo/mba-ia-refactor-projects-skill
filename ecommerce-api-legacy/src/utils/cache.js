class CacheStore {
  constructor() {
    this.items = new Map();
  }

  set(key, value) {
    console.log(`[LOG] Salvando no cache: ${key}`);
    this.items.set(key, value);
  }

  get(key) {
    return this.items.get(key);
  }
}

module.exports = CacheStore;

