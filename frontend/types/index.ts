// ─── Auth ────────────────────────────────────────────────────────────────────

export interface AuthTokens {
  access: string;
  refresh: string;
}

export interface LoginCredentials {
  email: string;
  password: string;
}

export interface RegisterData {
  email: string;
  first_name: string;
  last_name: string;
  password: string;
  password_confirm: string;
  phone?: string;
}

// ─── User ────────────────────────────────────────────────────────────────────

export type UserStatus = 'active' | 'inactive' | 'suspended';

export interface User {
  id: string;
  email: string;
  first_name: string;
  last_name: string;
  full_name: string;
  phone?: string;
  avatar?: string;
  department?: string;
  job_title?: string;
  status: UserStatus;
  is_verified: boolean;
  created_at: string;
  last_login_ip?: string;
  roles: RoleMinimal[];
  permissions: string[];          // codenames like 'user_management.create' or ['*']
  accessible_modules: ModuleAccess[];
}

export interface RoleMinimal {
  id: string;
  name: string;
  codename: string;
}

export interface ModuleAccess {
  id: string;
  name: string;
  codename: string;
  icon: string;
}

// ─── Role ────────────────────────────────────────────────────────────────────

export interface Role {
  id: string;
  name: string;
  codename: string;
  description: string;
  is_system: boolean;
  is_active: boolean;
  permission_count?: number;
  user_count?: number;
  permissions?: RolePermissionItem[];
  created_at: string;
  updated_at?: string;
}

export interface RolePermissionItem {
  id: string;
  codename: string;
  action: string;
  module: string;
  module_codename: string;
}

// ─── Permission ───────────────────────────────────────────────────────────────

export type PermissionAction =
  | 'view' | 'create' | 'edit' | 'delete'
  | 'export' | 'import' | 'approve' | 'reject' | 'assign' | 'cancel';

export interface Permission {
  id: string;
  module: string;
  module_name: string;
  module_codename: string;
  action: PermissionAction;
  codename: string;
  description: string;
  is_active: boolean;
  created_at: string;
}

export interface PermissionsByModule {
  module_id: string;
  module_name: string;
  module_codename: string;
  permissions: Permission[];
}

// ─── Module ───────────────────────────────────────────────────────────────────

export interface Module {
  id: string;
  name: string;
  codename: string;
  description: string;
  icon: string;
  parent?: string;
  order: number;
  is_active: boolean;
  children: Module[];
  created_at: string;
}

// ─── API Response ─────────────────────────────────────────────────────────────

export interface ApiResponse<T = unknown> {
  success: boolean;
  message: string;
  data?: T;
  errors?: Record<string, string | string[]>;
  status_code?: number;
}

export interface PaginatedResponse<T> {
  success: boolean;
  count: number;
  total_pages: number;
  current_page: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

// ─── UI ───────────────────────────────────────────────────────────────────────

export interface TableColumn<T> {
  key: keyof T | string;
  header: string;
  render?: (value: unknown, row: T) => React.ReactNode;
  sortable?: boolean;
  width?: string;
}

export interface FilterParams {
  search?: string;
  status?: string;
  role?: string;
  page?: number;
  page_size?: number;
  ordering?: string;
}
