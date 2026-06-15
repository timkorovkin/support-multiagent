package handlers

import (
	"bytes"
	"encoding/json"
	"fmt"
	"io"
	"log/slog"
	"net/http"
	"os"
	"time"

	"github.com/gin-gonic/gin"
	"github.com/timkorovkin/support-gateway/internal/models"
)

var orchestratorURL = func() string {
	if u := os.Getenv("ORCHESTRATOR_URL"); u != "" {
		return u
	}
	return "http://localhost:8000"
}()

var httpClient = &http.Client{Timeout: 10 * time.Second}

// Health — статус шлюза.
func Health(c *gin.Context) {
	c.JSON(http.StatusOK, models.HealthResponse{
		Status:  "ok",
		Service: "go-gateway",
		Version: "1.0.0",
	})
}

// CreateTicket — принимает тикет и проксирует в оркестратор.
func CreateTicket(c *gin.Context) {
	var req models.TicketRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusBadRequest, models.ErrorResponse{
			Error:   "invalid request",
			Details: err.Error(),
		})
		return
	}

	body, _ := json.Marshal(req)
	resp, err := httpClient.Post(
		fmt.Sprintf("%s/api/v1/tickets/", orchestratorURL),
		"application/json",
		bytes.NewReader(body),
	)
	if err != nil {
		slog.Error("orchestrator unreachable", "err", err)
		c.JSON(http.StatusServiceUnavailable, models.ErrorResponse{
			Error: "orchestrator unavailable",
		})
		return
	}
	defer resp.Body.Close()

	data, _ := io.ReadAll(resp.Body)
	c.Data(resp.StatusCode, "application/json", data)
}

// GetTicket — получить тикет по ID.
func GetTicket(c *gin.Context) {
	id := c.Param("id")
	resp, err := httpClient.Get(fmt.Sprintf("%s/api/v1/tickets/%s", orchestratorURL, id))
	if err != nil {
		c.JSON(http.StatusServiceUnavailable, models.ErrorResponse{Error: "orchestrator unavailable"})
		return
	}
	defer resp.Body.Close()
	data, _ := io.ReadAll(resp.Body)
	c.Data(resp.StatusCode, "application/json", data)
}

// ListTickets — список всех тикетов.
func ListTickets(c *gin.Context) {
	resp, err := httpClient.Get(fmt.Sprintf("%s/api/v1/tickets/", orchestratorURL))
	if err != nil {
		c.JSON(http.StatusServiceUnavailable, models.ErrorResponse{Error: "orchestrator unavailable"})
		return
	}
	defer resp.Body.Close()
	data, _ := io.ReadAll(resp.Body)
	c.Data(resp.StatusCode, "application/json", data)
}
