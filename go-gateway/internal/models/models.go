package models

// TicketRequest — входящий тикет от пользователя/внешней системы.
type TicketRequest struct {
	Title       string `json:"title"       binding:"required,min=3,max=200"`
	Description string `json:"description" binding:"required,min=10"`
	UserEmail   string `json:"user_email"  binding:"required,email"`
}

// TicketResponse — ответ оркестратора.
type TicketResponse struct {
	ID        string `json:"id"`
	Title     string `json:"title"`
	Status    string `json:"status"`
	UserEmail string `json:"user_email"`
	CreatedAt string `json:"created_at"`
}

// ErrorResponse — стандартный ответ с ошибкой.
type ErrorResponse struct {
	Error   string `json:"error"`
	Details string `json:"details,omitempty"`
}

// HealthResponse — статус сервиса.
type HealthResponse struct {
	Status  string `json:"status"`
	Service string `json:"service"`
	Version string `json:"version"`
}
