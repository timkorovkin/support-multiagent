package middleware

import (
	"log/slog"
	"net/http"
	"sync"
	"time"

	"github.com/gin-gonic/gin"
)

// Logger — middleware для структурированного логирования запросов.
func Logger() gin.HandlerFunc {
	return func(c *gin.Context) {
		start := time.Now()
		c.Next()
		slog.Info("request",
			"method", c.Request.Method,
			"path", c.Request.URL.Path,
			"status", c.Writer.Status(),
			"latency_ms", time.Since(start).Milliseconds(),
			"ip", c.ClientIP(),
		)
	}
}

// RateLimiter — простой in-memory rate limiter (100 rps на IP).
func RateLimiter(rps int) gin.HandlerFunc {
	type entry struct {
		count    int
		resetAt  time.Time
	}
	var (
		mu    sync.Mutex
		store = make(map[string]*entry)
	)

	return func(c *gin.Context) {
		ip := c.ClientIP()
		now := time.Now()

		mu.Lock()
		e, ok := store[ip]
		if !ok || now.After(e.resetAt) {
			store[ip] = &entry{count: 1, resetAt: now.Add(time.Second)}
			mu.Unlock()
			c.Next()
			return
		}
		e.count++
		if e.count > rps {
			mu.Unlock()
			c.JSON(http.StatusTooManyRequests, gin.H{"error": "rate limit exceeded"})
			c.Abort()
			return
		}
		mu.Unlock()
		c.Next()
	}
}
