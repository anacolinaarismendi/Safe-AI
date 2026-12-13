import type { Metadata } from "next";
import "./globals.css";
import { LanguageProvider } from "@/context/LanguageContext";

export const metadata: Metadata = {
  title: "Safe-AI | Prototipo de Auditoría Farmacológica con Datos Sintéticos",
  description:
    "Prototipo educativo y técnico de soporte a la prescripción basado en reglas de interacciones farmacológicas y datos sintéticos.",
  keywords: [
    "Safe-AI",
    "Prototipo",
    "Datos Sintéticos",
    "Interacciones Medicamentosas",
    "HL7 FHIR",
    "CDS Hooks",
    "OpenFDA FAERS",
  ],
  authors: [{ name: "Safe-AI" }],
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="es" className="scroll-smooth">
      <body className="antialiased font-sans bg-[#f8fafc] text-slate-900 selection:bg-blue-900 selection:text-white">
        <LanguageProvider>{children}</LanguageProvider>
      </body>
    </html>
  );
}
