import { useState, useCallback } from "react";
import { apiFetch } from "../lib/api";
import type { AIQueryRequest, AIQueryResponse, AISummaryBase } from "../types/models";

export function useAI() {
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const queryAI = useCallback(async (request: AIQueryRequest): Promise<AIQueryResponse> => {
    setIsLoading(true);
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
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, []);

  const getAISummary = useCallback(async (opportunityId: string): Promise<AISummaryBase> => {
    setIsLoading(true);
    setError(null);
    try {
      const response = await apiFetch<AISummaryBase>(
        `/api/opportunities/${opportunityId}/ai-summary`
      );
      return response;
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to get AI summary";
      setError(message);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, []);

  const createAISummary = useCallback(
    async (
      opportunityId: string,
      summary: string,
      priorityRecommendation: string
    ): Promise<AISummaryBase> => {
      setIsLoading(true);
      setError(null);
      try {
        const response = await apiFetch<AISummaryBase>(
          `/api/opportunities/${opportunityId}/ai-summary`,
          {
            method: "POST",
            body: JSON.stringify({
              opportunity_id: opportunityId,
              summary,
              priority_recommendation: priorityRecommendation,
            }),
          }
        );
        return response;
      } catch (err) {
        const message = err instanceof Error ? err.message : "Failed to create AI summary";
        setError(message);
        throw err;
      } finally {
        setIsLoading(false);
      }
    },
    []
  );

  return {
    isLoading,
    error,
    queryAI,
    getAISummary,
    createAISummary,
  };
}
