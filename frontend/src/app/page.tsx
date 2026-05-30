"use client";

import { useAuth } from "@/contexts/AuthContext";
import { useRouter } from "next/navigation";
import { useEffect } from "react";
import { tokens } from "@/styles/tokens";

export default function HomePage() {
  const { isAuthenticated, isLoading } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!isLoading) {
      if (isAuthenticated) {
        router.replace("/opportunities");
      } else {
        router.replace("/login");
      }
    }
  }, [isAuthenticated, isLoading, router]);

  return (
    <div
      style={{
        minHeight: "100vh",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        backgroundColor: tokens.colors.background,
        fontFamily: tokens.typography.font_family,
      }}
    >
      <div
        style={{
          textAlign: "center",
          color: tokens.colors.text_primary,
        }}
      >
        <div
          style={{
            fontSize: tokens.typography.headings.h1.size,
            fontWeight: tokens.typography.headings.h1.weight,
            marginBottom: tokens.spacing.md,
          }}
        >
          CMR Test
        </div>
        <div
          style={{
            fontSize: tokens.typography.body.default.size,
            color: tokens.colors.text_secondary,
          }}
        >
          Cargando...
        </div>
      </div>
    </div>
  );
}