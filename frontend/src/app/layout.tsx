import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
    title: "Travel Assistant - LangGraph Demo",
    description: "A practical case of building a Travel Assistant with LangGraph",
};

export default function RootLayout({
    children,
}: {
    children: React.ReactNode;
}) {
    return (
        <html lang="es">
            <body className="bg-gray-100">{children}</body>
        </html>
    );
}
