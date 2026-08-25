import express from "express";
import cors from "cors";
import dotenv from "dotenv";
import jwt from "jsonwebtoken";
import pkg from "pg";

dotenv.config();

const { Pool } = pkg;
const app = express();
const PORT = process.env.PORT || 3000;
const JWT_SECRET = process.env.JWT_SECRET;

// Conexión a Neon PostgreSQL
const pool = new Pool({
  connectionString: process.env.DATABASE_URL,
  ssl: { rejectUnauthorized: false }
});

// Crear tabla automática de usuarios al iniciar
const initDb = async () => {
  try {
    await pool.query(`
      CREATE TABLE IF NOT EXISTS usuarios (
        id SERIAL PRIMARY KEY,
        usuario VARCHAR(50) UNIQUE NOT NULL,
        password VARCHAR(255) NOT NULL,
        creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
      );
    `);
    console.log("Conectado a Neon PostgreSQL: Tabla 'usuarios' lista.");
  } catch (err) {
    console.error("Error conectando a la BD de Neon:", err.message);
  }
};

initDb();

const allowedOrigins = (process.env.FRONTEND_URL || "")
  .split(",")
  .map((origin) => origin.trim().replace(/\/$/, ""))
  .filter(Boolean);

app.use(
  cors({
    origin(origin, callback) {
      if (!origin || allowedOrigins.length === 0 || allowedOrigins.includes(origin.replace(/\/$/, ""))) {
        return callback(null, true);
      }
      return callback(new Error("Origen no permitido"));
    },
    methods: ["GET", "POST", "OPTIONS"],
    allowedHeaders: ["Content-Type", "Authorization"],
  })
);

app.use(express.json());

app.get("/", (_req, res) => {
  res.json({ ok: true, service: "FORMACERO API" });
});

app.get("/api/health", (_req, res) => {
  res.json({ ok: true, status: "online" });
});

app.post("/api/login", (req, res) => {
  const { usuario, password } = req.body || {};

  if (!usuario || !password) {
    return res.status(400).json({ message: "Usuario y contraseña son obligatorios" });
  }

  if (!process.env.ADMIN_USER || !process.env.ADMIN_PASSWORD || !JWT_SECRET) {
    console.error("Faltan variables de entorno en Render.");
    return res.status(500).json({ message: "El servidor no está configurado correctamente." });
  }

  if (usuario !== process.env.ADMIN_USER || password !== process.env.ADMIN_PASSWORD) {
    return res.status(401).json({ message: "Usuario o contraseña incorrectos" });
  }

  const token = jwt.sign({ usuario }, JWT_SECRET, { expiresIn: "8h" });
  return res.json({ ok: true, token, usuario });
});

function auth(req, res, next) {
  const header = req.headers.authorization || "";
  const token = header.startsWith("Bearer ") ? header.slice(7) : null;

  if (!token || !JWT_SECRET) {
    return res.status(401).json({ message: "No autorizado" });
  }

  try {
    req.user = jwt.verify(token, JWT_SECRET);
    next();
  } catch {
    return res.status(401).json({ message: "Sesión inválida o vencida" });
  }
}

app.get("/api/me", auth, (req, res) => {
  res.json({ ok: true, usuario: req.user.usuario });
});

app.use((err, _req, res, _next) => {
  console.error(err.message);
  res.status(500).json({ message: err.message || "Error interno del servidor" });
});

app.listen(PORT, "0.0.0.0", () => {
  console.log(`FORMACERO API ejecutándose en puerto ${PORT}`);
});
