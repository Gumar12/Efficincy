export interface Project {
  id: number;
  name: string;
  description: string | null;
  color: string | null;
  created_at: string;
  notes_count: number;
  last_note_at: string | null;
  is_selected_today: boolean;
}

export interface ProjectCreate {
  name: string;
  description?: string | null;
  color?: string | null;
}

export type ProjectUpdate = Partial<ProjectCreate>;

export interface Note {
  id: number;
  content: string;
  project_id: number;
  project_name: string | null;
  session_id: number | null;
  created_at: string;
  updated_at: string;
}

export interface NoteCreate {
  content: string;
  project_id: number;
}
