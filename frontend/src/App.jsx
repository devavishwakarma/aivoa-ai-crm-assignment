import { useState, useEffect } from "react";
import axios from "axios";
import "./App.css";
import { useDispatch, useSelector } from "react-redux";
import { setHistory } from "./historySlice";

function App() {
  const emptyForm = {
    hcp_name: "",
    interaction_type: "",
    discussion: "",
    sentiment: "",
    follow_up: "",
  };

  const [form, setForm] = useState(emptyForm);
  const [aiText, setAiText] = useState("");
  const [response, setResponse] = useState("");
  const [editId, setEditId] = useState(null);
  const [search, setSearch] = useState("");

  const dispatch = useDispatch();
  const history = useSelector((state) => state.history.items);

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const loadHistory = async () => {
    const res = await axios.get("http://127.0.0.1:8000/interactions");
    dispatch(setHistory(res.data));
  };

  useEffect(() => {
    loadHistory();
  }, []);

  const saveInteraction = async () => {
    if (editId) {
      await axios.put(`http://127.0.0.1:8000/interactions/${editId}`, form);
      alert("Updated Successfully");
      setEditId(null);
    } else {
      await axios.post("http://127.0.0.1:8000/interactions", form);
      alert("Saved Successfully");
    }

    setForm(emptyForm);
    loadHistory();
  };

  const summarize = async () => {
    const res = await axios.post(
      "http://127.0.0.1:8000/ai/summarize",
      {
        text: aiText,
      }
    );

    setResponse(res.data.summary);
  };

  const followup = async () => {
    const res = await axios.post(
      "http://127.0.0.1:8000/ai/followup",
      {
        text: aiText,
      }
    );

    setResponse(res.data.followup);
  };

  const editItem = (item) => {
    setForm(item);
    setEditId(item.id);
  };

  const deleteInteraction = async (id) => {
    await axios.delete(`http://127.0.0.1:8000/interactions/${id}`);
    loadHistory();
  };

  const autofill = async () => {
    try {
      const res = await axios.post(
        "http://127.0.0.1:8000/ai/extract",
        { text: aiText }
      );

      const cleaned = res.data.data
        .replace(/```json/g, "")
        .replace(/```/g, "")
        .trim();

      const parsed = JSON.parse(cleaned);

      setForm(parsed);
      setResponse("Form auto-filled successfully.");
    } catch (error) {
      alert("Auto fill failed");
      console.log(error);
    }
  };

  const applyCorrection = async () => {
    try {
      const res = await axios.post(
        "http://127.0.0.1:8000/ai/correct",
        {
          form: form,
          instruction: aiText,
        }
      );

      const cleaned = res.data.data
        .replace(/```json/g, "")
        .replace(/```/g, "")
        .trim();

      const parsed = JSON.parse(cleaned);

      setForm(parsed);
      setResponse("Form corrected successfully.");
      setAiText("");
    } catch (error) {
      alert("Correction failed");
    }
  };

  return (
    <div className="container">
      <h1>AIVOA AI CRM - HCP Interaction</h1>

      <div className="grid">
        <div className="card">
          <h2>{editId ? "Edit Interaction" : "Log Interaction"}</h2>

          <input
            name="hcp_name"
            value={form.hcp_name}
            placeholder="Doctor Name"
            onChange={handleChange}
          />

          <input
            name="interaction_type"
            value={form.interaction_type}
            placeholder="Meeting Type"
            onChange={handleChange}
          />

          <textarea
            name="discussion"
            value={form.discussion}
            placeholder="Discussion Notes"
            onChange={handleChange}
          ></textarea>

          <input
            name="sentiment"
            value={form.sentiment}
            placeholder="Sentiment"
            onChange={handleChange}
          />

          <input
            name="follow_up"
            value={form.follow_up}
            placeholder="Follow Up"
            onChange={handleChange}
          />

          <button onClick={saveInteraction}>
            {editId ? "Update Interaction" : "Save Interaction"}
          </button>
        </div>

        <div className="card">
          <h2>AI Assistant</h2>

          <textarea
            placeholder="Describe doctor interaction..."
            value={aiText}
            onChange={(e) => setAiText(e.target.value)}
          ></textarea>

          <div className="btns">
            <button onClick={summarize}>Summarize</button>
            <button onClick={followup}>Follow-up</button>
            <button onClick={autofill}>Auto Fill</button>
            <button onClick={applyCorrection}>Apply Correction</button>
          </div>

          <div className="response">{response}</div>
        </div>
      </div>

      <div className="card history">
        <h2>Interaction History</h2>

        <input
          placeholder="Search Doctor Name..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />

        {history
          .filter((item) =>
            item.hcp_name.toLowerCase().includes(search.toLowerCase())
          )
          .map((item) => (
            <div key={item.id} className="historyItem">
              <b>{item.hcp_name}</b> - {item.interaction_type}
              <br />
              {item.discussion}
              <br />

              <button onClick={() => editItem(item)}>Edit</button>

              <button onClick={() => deleteInteraction(item.id)}>
                Delete
              </button>
            </div>
          ))}
      </div>
    </div>
  );
}

export default App;