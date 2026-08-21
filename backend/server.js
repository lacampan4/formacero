import express from "express";
import cors from "cors";
import dotenv from "dotenv";
import jwt from "jsonwebtoken";

dotenv.config();
const app = express();
const PORT = process.env.PORT || 3000;
const allowedOrigins = (process.env.FRONTEND_URL || "").split(",").map(x => x.trim()).filter(Boolean);
app.use(cors({ origin(origin, cb) { if (!origin || allowedOrigins.length === 0 || allowedOrigins.includes(origin)) return cb(null, true); cb(new Error("Origen no permitido")); }, methods:["GET","POST"], allowedHeaders:["Content-Type","Authorization"] }));
app.use(express.json());

app.get("/", (req,res)=>res.json({ok:true, service:"FORMACERO API"}));
app.get("/api/health", (req,res)=>res.json({ok:true, status:"online"}));

app.post("/api/login", (req,res)=>{
  const {usuario,password}=req.body || {};
  if(!usuario || !password) return res.status(400).json({message:"Usuario y contraseña son obligatorios"});
  if(usuario !== process.env.ADMIN_USER || password !== process.env.ADMIN_PASSWORD) return res.status(401).json({message:"Usuario o contraseña incorrectos"});
  const token=jwt.sign({usuario}, process.env.JWT_SECRET, {expiresIn:"8h"});
  res.json({ok:true, token, usuario});
});

function auth(req,res,next){
  const header=req.headers.authorization || "";
  const token=header.startsWith("Bearer ") ? header.slice(7) : null;
  if(!token) return res.status(401).json({message:"No autorizado"});
  try { req.user=jwt.verify(token,process.env.JWT_SECRET); next(); }
  catch { return res.status(401).json({message:"Sesión inválida o vencida"}); }
}
app.get("/api/me",auth,(req,res)=>res.json({ok:true,usuario:req.user.usuario}));

app.use((err,req,res,next)=>{ console.error(err.message); res.status(500).json({message:"Error interno del servidor"}); });
app.listen(PORT,()=>console.log(`FORMACERO API ejecutándose en puerto ${PORT}`));
