import { useState, useCallback } from "react";
import { apiFetch } from "../lib/api";
import type {
  OpportunityBase,
  OpportunityCreate,
  OpportunityUpdate,
  OpportunityFilter,
  OpportunityListResponse,
  UserBase,
} from "../types/models";

export function useOpportunities() {
  const [data, setData] = useState<OpportunityListResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const getOpportunities = useCallback(async (filters?: OpportunityFilter): Promise<OpportunityListResponse> => {
    setLoading(true);
    setError(null);
    try {
      const params = new URLSearchParams();
      if (filters) {
        if (filters.status) params.append("status", filters.status);
        if (filters.responsible_id) params.append("responsible_id", filters.responsible_id);
        if (filters.priority) params.append("priority", filters.priority);
        if (filters.search) params.append("search", filters.search);
        if (filters.page) params.append("page", String(filters.page));
        if (filters.page_size) params.append("page_size", String(filters.page_size));
      }
      const url = `/api/opportunities${params.toString() ? `?${params.toString()}` : ""}`;
      const response = await apiFetch<OpportunityListResponse>(url);
      setData(response);
      return response;
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to fetch opportunities";
      setError(message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  const createOpportunity = useCallback(async (opp: OpportunityCreate): Promise<OpportunityBase> => {
    setLoading(true);
    setError(null);
    try {
      const response = await apiFetch<OpportunityBase>("/api/opportunities", {
        method: "POST",
        body: JSON.stringify(opp),
      });
      setData(prev => {
        if (!prev) return prev;
        return {
          ...prev,
          total: prev.total + 1,
          opportunities: [response, ...prev.opportunities],
        };
      });
      return response;
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to create opportunity";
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
      setData(prev => {
        if (!prev) return prev;
        return {
          ...prev,
          opportunities: prev.opportunities.map(o => o.id === id ? response : o),
        };
      });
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
      setData(prev => {
        if (!prev) return prev;
        return {
          ...prev,
          total: Math.max(0, prev.total - 1),
          opportunities: prev.opportunities.filter(o => o.id !== id),
        };
      });
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to delete opportunity";
      setError(message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  const getOpportunity = useCallback(async (id: string): Promise<OpportunityBase> => {
    setLoading(true);
    setError(null);
    try {
      const response = await apiFetch<OpportunityBase>(`/api/opportunities/${id}`);
      return response;
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to fetch opportunity";
      setError(message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  const getUsers = useCallback(async (): Promise<UserBase[]> => {
    setLoading(true);
    setError(null);
    try {
      const response = await apiFetch<UserBase[]>("/api/users");
      return response;
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to fetch users";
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
    getOpportunities,
    createOpportunity,
    updateOpportunity,
    deleteOpportunity,
    getOpportunity,
    getUsers,
  };
}