import { useState, useCallback } from "react";
import { apiFetch } from "../lib/api";
import type { AISummary, AISummaryCreate, AIQueryRequest, AIQueryResponse, OpportunityBase } from "../types/models";

export function useAISummary() {
  const [data, setData] = useState<AISummary | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const getAISummary = useCallback(async (opportunityId: string): Promise<AISummary | null> => {
    setLoading(true);
    setError(null);
    try {
      const response = await apiFetch<AISummary>(
        `/api/opportunities/${opportunityId}/ai-summary`
      );
      setData(response);
      return response;
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to fetch AI summary";
      setError(message);
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  const createAISummary = useCallback(
    async (opportunityId: string, summary: string, priorityRecommendation: string): Promise<AISummary | null> => {
      setLoading(true);
      setError(null);
      try {
        const payload: AISummaryCreate = {
          opportunity_id: opportunityId,
          summary,
          priority_recommendation: priorityRecommendation,
        };
        const response = await apiFetch<AISummary>(
          `/api/opportunities/${opportunityId}/ai-summary`,
          {
            method: "POST",
            body: JSON.stringify(payload),
          }
        );
        setData(response);
        return response;
      } catch (err) {
        const message = err instanceof Error ? err.message : "Failed to create AI summary";
        setError(message);
        return null;
      } finally {
        setLoading(false);
      }
    },
    []
  );

  const queryAI = useCallback(async (request: AIQueryRequest): Promise<AIQueryResponse | null> => {
    setLoading(true);
    setError(null);
    try {
      const response = await apiFetch<AIQueryResponse>("/api/ai/query", {
        method: "POST",
        body: JSON.stringify(request),
      });
      return response;
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to query AI";
      setError(message);
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  const clearData = useCallback(() => {
    setData(null);
    setError(null);
  }, []);

  return {
    data,
    loading,
    error,
    getAISummary,
    createAISummary,
    queryAI,
    clearData,
  };
}