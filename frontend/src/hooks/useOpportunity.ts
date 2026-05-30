import { useState, useCallback } from "react";
import { apiFetch } from "../lib/api";
import type { OpportunityBase, OpportunityUpdate } from "../types/models";

export function useOpportunity() {
  const [data, setData] = useState<OpportunityBase | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const getOpportunity = useCallback(async (id: string): Promise<OpportunityBase> => {
    setLoading(true);
    setError(null);
    try {
      const response = await apiFetch<OpportunityBase>(`/api/opportunities/${id}`);
      setData(response);
      return response;
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to fetch opportunity";
      setError(message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  const updateOpportunity = useCallback(async (id: string, opp: OpportunityUpdate): Promise<OpportunityBase> => {
    setLoading(true);
    setError(null);
    try {
      const response = await apiFetch<OpportunityBase>(`/api/opportunities/${id}`, {
        method: "PUT",
        body: JSON.stringify(opp),
      });
      setData(response);
      return response;
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to update opportunity";
      setError(message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  const deleteOpportunity = useCallback(async (id: string): Promise<void> => {
    setLoading(true);
    setError(null);
    try {
      await apiFetch<void>(`/api/opportunities/${id}`, {
        method: "DELETE",
      });
      setData(null);
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to delete opportunity";
      setError(message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  const clearError = useCallback(() => {
    setError(null);
  }, []);

  const clearData = useCallback(() => {
    setData(null);
  }, []);

  return {
    data,
    loading,
    error,
    getOpportunity,
    updateOpportunity,
    deleteOpportunity,
    clearError,
    clearData,
  };
}