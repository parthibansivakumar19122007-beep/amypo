
const API_BASE_URL = "http://127.0.0.1:8000";

async function request(endpoint, options = {}) {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(
      typeof data.detail === "string"
        ? data.detail
        : `Request failed: ${response.status}`
    );
  }

  return data;
}

export const api = {
  health: () => request("/api/health"),

  getFeedback: () => request("/api/feedback"),
  submitFeedback: (data) =>
    request("/api/feedback", {
      method: "POST",
      body: JSON.stringify(data),
    }),

  getAttendance: () => request("/api/attendance"),
  markAttendance: (data) =>
    request("/api/attendance", {
      method: "POST",
      body: JSON.stringify(data),
    }),

  getEvents: () => request("/api/events"),
  createEvent: (data) =>
    request("/api/events", {
      method: "POST",
      body: JSON.stringify(data),
    }),

  getMenu: (menuDate) =>
    request(
      menuDate
        ? `/api/menu?menu_date=${encodeURIComponent(menuDate)}`
        : "/api/menu"
    ),

  saveMenu: (data) =>
    request("/api/menu", {
      method: "POST",
      body: JSON.stringify(data),
    }),

  getTickets: () => request("/api/tickets"),
  createTicket: (data) =>
    request("/api/tickets", {
      method: "POST",
      body: JSON.stringify(data),
    }),
};
