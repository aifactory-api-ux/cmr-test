import { useState, useCallback } from "react";
import { apiFetch } from "../lib/api";
import type { UserBase } from "../types/models";

export function useUsers() {
  const [data, setData] = useState<UserBase[] | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const getUsers = useCallback(async (): Promise<UserBase[]> => {
    setLoading(true);
    setError(null);
    try {
      const response = await apiFetch<UserBase[]>("/api/users");
      setData(response);
      return response;
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to fetch users";
      setError(message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  const getUserById = useCallback(async (id: string): Promise<UserBase> => {
    setLoading(true);
    setError(null);
    try {
      const response = await apiFetch<UserBase>(`/api/users/${id}`);
      return response;
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to fetch user";
      setError(message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  return {
    data,
    loading,
    error,
    getUsers,
    getUserById,
  };
}