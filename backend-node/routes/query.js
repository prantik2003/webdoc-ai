const express = require("express");
const axios = require("axios");
const multer = require("multer");
const FormData = require("form-data");
const fs = require("fs");

const router = express.Router();
const upload = multer({ dest: "uploads/" }); // temporary storage

router.post("/ask", async (req, res) => {
  try {
    const response = await axios.post("http://localhost:8000/ask", {
      question: req.body.question,
      session_id: req.body.session_id,
      chat_history: req.body.chat_history || [],
    });

    res.json(response.data);
  } catch (error) {
    console.error("Error communicating with RAG engine", error.message);
    res.status(500).json({ error: "Error communicating with RAG engine" });
  }
});

router.post("/upload", upload.single("file"), async (req, res) => {
  try {
    if (!req.file) {
      return res.status(400).json({ error: "No file uploaded" });
    }

    // Forward file to python engine
    const formData = new FormData();
    formData.append("file", fs.createReadStream(req.file.path), req.file.originalname);

    const response = await axios.post("http://localhost:8000/upload", formData, {
      headers: formData.getHeaders(),
    });

    // Clean up temp file
    fs.unlinkSync(req.file.path);

    res.json(response.data);
  } catch (error) {
    console.error("Error uploading file to RAG engine", error.message);
    // Cleanup if there's an error
    if (fs.existsSync(req.file.path)) fs.unlinkSync(req.file.path);
    res.status(500).json({ error: "Error uploading file to RAG engine" });
  }
});

router.post("/upload-url", async (req, res) => {
  try {
    if (!req.body.url) {
      return res.status(400).json({ error: "No URL provided" });
    }

    const response = await axios.post("http://localhost:8000/upload-url", {
      url: req.body.url
    });

    res.json(response.data);
  } catch (error) {
    console.error("Error sending URL to RAG engine", error.message);
    res.status(500).json({ error: "Error processing URL in RAG engine" });
  }
});

module.exports = router;
