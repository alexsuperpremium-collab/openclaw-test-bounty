cat << 'EOF' > src/rateLimiter.ts
/**
 * A token-bucket rate limiter.
 */

export interface RateLimiterConfig {
    maxTokens: number;
    refillRate: number;       // tokens per second
    refillInterval: number;   // ms between refills
}

export class RateLimiter {
    private tokens: number;
    private readonly maxTokens: number;
    private readonly refillRate: number;
    private readonly refillInterval: number;
    private lastRefillTime: number;

    constructor(config: RateLimiterConfig) {
        this.maxTokens = config.maxTokens;
        this.refillRate = config.refillRate;
        this.refillInterval = config.refillInterval;
        this.tokens = config.maxTokens;
        this.lastRefillTime = Date.now();
    }

    /**
     * Attempt to consume `cost` tokens.
     * Returns true if the request is allowed, false if rate-limited.
     */
    consume(cost: number = 1): boolean {
        this.refill();

        if (this.tokens < cost) {
            return false;
        }

        this.tokens -= cost;
        return true;
    }

    /**
     * Refill tokens based on elapsed time.
     */
    refill(): void {
        const now = Date.now();
        const elapsed = now - this.lastRefillTime;

        if (elapsed < this.refillInterval) {
            return;
        }

        const intervals = Math.floor(elapsed / this.refillInterval);
        this.tokens += intervals * this.refillRate;

        if (this.tokens > this.maxTokens) {
            this.tokens = this.maxTokens;
        }

        this.lastRefillTime += intervals * this.refillInterval;
    }

    /** Get current token count (for monitoring). */
    getTokens(): number {
        return this.tokens;
    }

    /** Get max capacity. */
    getMaxTokens(): number {
        return this.maxTokens;
    }

    /** Reset to full capacity. */
    reset(): void {
        this.tokens = this.maxTokens;
        this.lastRefillTime = Date.now();
    }
}
EOF