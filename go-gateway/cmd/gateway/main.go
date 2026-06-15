package main

import (
	"log/slog"
	"os"

	"github.com/gin-gonic/gin"
	"github.com/timkorovkin/support-gateway/internal/handlers"
	"github.com/timkorovkin/support-gateway/internal/middleware"
)

func main() {
	port := os.Getenv("PORT")
	if port == "" {
		port = "8080"
	}

	slog.Info("Starting Go Gateway", "port", port)

	r := gin.New()
	r.Use(gin.Recovery())
	r.Use(middleware.Logger())
	r.Use(middleware.RateLimiter(100))

	// Routes
	r.GET("/health", handlers.Health)

	v1 := r.Group("/api/v1")
	{
		v1.POST("/tickets", handlers.CreateTicket)
		v1.GET("/tickets", handlers.ListTickets)
		v1.GET("/tickets/:id", handlers.GetTicket)
	}

	if err := r.Run(":" + port); err != nil {
		slog.Error("Server failed", "err", err)
		os.Exit(1)
	}
}
