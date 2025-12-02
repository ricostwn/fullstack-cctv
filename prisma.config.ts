// Alternatif jika kode di atas error "Module not found":
import dotenv from 'dotenv';
dotenv.config();

export default {
  datasources: {
    db: {
      url: process.env.DATABASE_URL,
    },
  },
};