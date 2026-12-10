
import { useCallback, useEffect, useState } from "react";
import { api } from "./api";
import "./App.css";

const sections = [
  "Dashboard",
  "Feedback",
  "Attendance",
  "Events",
  "Food Menu",
  "Tickets",
];

function App() {
  const [active, setActive] = useState("Dashboard");
  const [health, setHealth] = useState("Checking");
  const [feedback, setFeedback] = useState([]);
  const [attendance, setAttendance] = useState([]);
  const [events, setEvents] = useState([]);
  const [menus, setMenus] = useState([]);
  const [tickets, setTickets] = useState([]);
  const [notice, setNotice] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const [feedbackForm, setFeedbackForm] = useState({
    student_name: "",
    category: "Cleaning",
    description: "",
  });

  const [ticketForm, setTicketForm] = useState({
    student_name: "",
    category: "Maintenance",
    description: "",
  });

  const loadData = useCallback(async () => {
    setError("");

    try {
      const results = await Promise.allSettled([
        api.health(),
        api.getFeedback(),
        api.getAttendance(),
        api.getEvents(),
        api.getMenu(),
        api.getTickets(),
      ]);

      setHealth(
        results[0].status === "fulfilled" ? "Connected" : "Offline"
      );

      if (results[1].status === "fulfilled")
        setFeedback(results[1].value.feedback || []);
      if (results[2].status === "fulfilled")
        setAttendance(results[2].value.attendance || []);
      if (results[3].status === "fulfilled")
        setEvents(results[3].value.events || []);
      if (results[4].status === "fulfilled")
        setMenus(results[4].value.menus || []);
      if (results[5].status === "fulfilled")
        setTickets(results[5].value.tickets || []);

      const failed = results.slice(1).some(
        (result) => result.status === "rejected"
      );

      if (failed) {
        setError("Some data could not be loaded. Check the backend and database.");
      }
    } catch {
      setHealth("Offline");
      setError("Cannot connect to the backend.");
    }
  }, []);

  useEffect(() => {
    loadData();
  }, [loadData]);

  async function submitForm(event, submitFunction, form, resetFunction, label) {
    event.preventDefault();
    setBusy(true);
    setNotice("");
    setError("");

    try {
      await submitFunction(form);
      setNotice(`${label} submitted successfully.`);
      resetFunction();
      await loadData();
    } catch (err) {
      setError(err.message || "Submission failed.");
    } finally {
      setBusy(false);
    }
  }

  const totalItems =
    feedback.length + attendance.length + events.length +
    menus.length + tickets.length;

  function renderDashboard() {
    return (
      <>
        <div className="welcome">
          <div>
            <p className="eyebrow">HOSTEL MANAGEMENT</p>
            <h2>Welcome to your hostel dashboard</h2>
            <p>Manage daily hostel activities in one place.</p>
          </div>
          <button className="secondary-button" onClick={loadData}>
            Refresh data
          </button>
        </div>

        <div className="stats-grid">
          <Stat title="Feedback" value={feedback.length} />
          <Stat title="Attendance records" value={attendance.length} />
          <Stat title="Events" value={events.length} />
          <Stat title="Tickets" value={tickets.length} />
        </div>

        <div className="panel">
          <h3>Backend connection</h3>
          <p>
            API status:{" "}
            <span className={health === "Connected" ? "online" : "offline"}>
              {health}
            </span>
          </p>
          <p className="muted">
            {totalItems} records currently loaded from the API.
          </p>
        </div>

        <div className="quick-grid">
          {sections.slice(1).map((section) => (
            <button
              className="quick-card"
              key={section}
              onClick={() => setActive(section)}
            >
              <span>{section}</span>
              <span className="arrow">→</span>
            </button>
          ))}
        </div>
      </>
    );
  }

  function renderFeedback() {
    return (
      <div className="content-grid">
        <form
          className="panel form-panel"
          onSubmit={(event) =>
            submitForm(
              event,
              api.submitFeedback,
              feedbackForm,
              () =>
                setFeedbackForm({
                  student_name: "",
                  category: "Cleaning",
                  description: "",
                }),
              "Feedback"
            )
          }
        >
          <h3>Submit feedback</h3>
          <label>
            Student name
            <input
              required
              maxLength="100"
              value={feedbackForm.student_name}
              onChange={(e) =>
                setFeedbackForm({ ...feedbackForm, student_name: e.target.value })
              }
              placeholder="Enter your name"
            />
          </label>
          <label>
            Category
            <select
              value={feedbackForm.category}
              onChange={(e) =>
                setFeedbackForm({ ...feedbackForm, category: e.target.value })
              }
            >
              <option>Cleaning</option>
              <option>Food</option>
              <option>Laundry</option>
              <option>Facilities</option>
              <option>Other</option>
            </select>
          </label>
          <label>
            Description
            <textarea
              required
              value={feedbackForm.description}
              onChange={(e) =>
                setFeedbackForm({ ...feedbackForm, description: e.target.value })
              }
              placeholder="Describe your feedback"
            />
          </label>
          <button disabled={busy} className="primary-button">
            {busy ? "Submitting..." : "Submit feedback"}
          </button>
        </form>

        <div className="panel">
          <h3>Recent feedback</h3>
          {feedback.length === 0 ? <p>No feedback yet.</p> : (
            <div className="record-list">
              {feedback.map((item) => (
                <article className="record" key={item.id}>
                  <strong>{item.category}</strong>
                  <p>{item.description}</p>
                  <small>{item.student_name} · {item.status}</small>
                </article>
              ))}
            </div>
          )}
        </div>
      </div>
    );
  }

  function renderTickets() {
    return (
      <div className="content-grid">
        <form
          className="panel form-panel"
          onSubmit={(event) =>
            submitForm(
              event,
              api.createTicket,
              ticketForm,
              () =>
                setTicketForm({
                  student_name: "",
                  category: "Maintenance",
                  description: "",
                }),
              "Ticket"
            )
          }
        >
          <h3>Create a ticket</h3>
          <label>
            Student name
            <input
              required
              maxLength="100"
              value={ticketForm.student_name}
              onChange={(e) =>
                setTicketForm({ ...ticketForm, student_name: e.target.value })
              }
              placeholder="Enter your name"
            />
          </label>
          <label>
            Request category
            <select
              value={ticketForm.category}
              onChange={(e) =>
                setTicketForm({ ...ticketForm, category: e.target.value })
              }
            >
              <option>Maintenance</option>
              <option>Cleaning</option>
              <option>Laundry</option>
              <option>Facility</option>
              <option>Other</option>
            </select>
          </label>
          <label>
            Description
            <textarea
              required
              value={ticketForm.description}
              onChange={(e) =>
                setTicketForm({ ...ticketForm, description: e.target.value })
              }
              placeholder="Describe what you need"
            />
          </label>
          <button disabled={busy} className="primary-button">
            {busy ? "Submitting..." : "Submit ticket"}
          </button>
        </form>

        <div className="panel">
          <h3>Submitted tickets</h3>
          {tickets.length === 0 ? <p>No tickets yet.</p> : (
            <div className="record-list">
              {tickets.map((item) => (
                <article className="record" key={item.id}>
                  <strong>#{item.id} · {item.category}</strong>
                  <p>{item.description}</p>
                  <small>{item.student_name} · {item.status}</small>
                </article>
              ))}
            </div>
          )}
        </div>
      </div>
    );
  }

  function renderAttendance() {
    return (
      <div className="panel">
        <h3>Attendance records</h3>
        {attendance.length === 0 ? <p>No attendance records found.</p> : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr><th>Student</th><th>Date</th><th>Status</th></tr>
              </thead>
              <tbody>
                {attendance.map((item) => (
                  <tr key={item.id}>
                    <td>{item.student_name}</td>
                    <td>{item.attendance_date}</td>
                    <td><span className="status">{item.status}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
        <p className="muted">Attendance marking is currently available through the API.</p>
      </div>
    );
  }

  function renderEvents() {
    return (
      <div className="panel">
        <h3>Hostel events and games</h3>
        {events.length === 0 ? <p>No events found.</p> : (
          <div className="record-list">
            {events.map((item) => (
              <article className="record" key={item.id}>
                <strong>{item.event_name}</strong>
                <p>{item.description || "No description provided."}</p>
                <small>{item.event_date} · {item.location || "Location not set"}</small>
              </article>
            ))}
          </div>
        )}
      </div>
    );
  }

  function renderMenu() {
    return (
      <div className="panel">
        <h3>Hostel food menu</h3>
        {menus.length === 0 ? <p>No food menus found.</p> : (
          <div className="record-list">
            {menus.map((item) => (
              <article className="record" key={item.id}>
                <strong>{item.meal_type}</strong>
                <p>{item.items}</p>
                <small>{item.menu_date}</small>
              </article>
            ))}
          </div>
        )}
      </div>
    );
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">H</div>
          <div>
            <h1>HostelHub</h1>
            <small>Management portal</small>
          </div>
        </div>

        <p className="nav-label">WORKSPACE</p>
        <nav>
          {sections.map((section) => (
            <button
              key={section}
              className={`nav-item ${active === section ? "selected" : ""}`}
              onClick={() => setActive(section)}
            >
              <span>{section}</span>
              {section === "Tickets" && tickets.length > 0 && (
                <span className="nav-count">{tickets.length}</span>
              )}
            </button>
          ))}
        </nav>

        <div className="sidebar-footer">
          <span className={health === "Connected" ? "online-dot" : "offline-dot"} />
          Backend {health}
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <p className="eyebrow">HOSTEL / {active.toUpperCase()}</p>
            <h2>{active}</h2>
          </div>
          <button className="secondary-button" onClick={loadData}>↻ Refresh</button>
        </header>

        {notice && <div className="notice">{notice}</div>}
        {error && <div className="error-message">{error}</div>}

        {active === "Dashboard" && renderDashboard()}
        {active === "Feedback" && renderFeedback()}
        {active === "Attendance" && renderAttendance()}
        {active === "Events" && renderEvents()}
        {active === "Food Menu" && renderMenu()}
        {active === "Tickets" && renderTickets()}
      </main>
    </div>
  );
}

function Stat({ title, value }) {
  return (
    <div className="stat-card">
      <p>{title}</p>
      <strong>{value}</strong>
      <span>Records from database</span>
    </div>
  );
}

export default App;
