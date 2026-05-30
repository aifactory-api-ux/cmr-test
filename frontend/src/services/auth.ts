import { apiFetch } from "../lib/api";
import type {
  AuthRequest,
  AuthResponse,
  UserBase,
} from "../types/models";

export interface AuthState {
  user: UserBase | null;
  token: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  error: string | null;
}

class AuthService {
  async login(credentials: AuthRequest): Promise<AuthResponse> {
    const response = await apiFetch<AuthResponse>("/api/auth/login", {
      method: "POST",
      body: JSON.stringify(credentials),
    });
    return response;
  }

  setAuthData(token: string, user: UserBase): void {
    localStorage.setItem("token", token);
    localStorage.setItem("user", JSON.stringify(user));
  }

  clearAuthData(): void {
    localStorage.removeItem("token");
    localStorage.removeItem("user");
  }

  getStoredAuth(): { token: string | null; user: UserBase | null } {
    const token = localStorage.getItem("token");
    const userStr = localStorage.getItem("user");
    const user = userStr ? JSON.parse(userStr) : null;
    return { token, user };
  }
}

export const authService = new AuthService();
