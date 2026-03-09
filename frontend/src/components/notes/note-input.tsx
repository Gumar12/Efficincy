"use client";

import { useState, useEffect, useRef, useCallback } from "react";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { api } from "@/lib/api";
import type { Project } from "@/types";

interface NoteInputProps {
  projectId?: number;
  onSaved: () => void;
}

export function NoteInput({ projectId, onSaved }: NoteInputProps) {
  const [content, setContent] = useState("");
  const [selectedProjectId, setSelectedProjectId] = useState<number | null>(
    projectId ?? null
  );
  const [projects, setProjects] = useState<Project[]>([]);
  const [saving, setSaving] = useState(false);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    api.projects.list().then(setProjects).catch(() => {});
  }, []);

  useEffect(() => {
    if (projectId) {
      setSelectedProjectId(projectId);
    }
  }, [projectId]);

  // JS fallback for auto-resize (in case field-sizing: content is not supported)
  const adjustHeight = useCallback(() => {
    const el = textareaRef.current;
    if (el) {
      el.style.height = "auto";
      el.style.height = el.scrollHeight + "px";
    }
  }, []);

  const canSave = content.trim().length > 0 && selectedProjectId !== null;

  const handleSave = async () => {
    if (!canSave || saving) return;
    setSaving(true);
    try {
      await api.notes.create({
        content: content.trim(),
        project_id: selectedProjectId!,
      });
      toast.success("Заметка сохранена");
      setContent("");
      if (textareaRef.current) {
        textareaRef.current.style.height = "auto";
      }
      onSaved();
    } catch (error) {
      toast.error(
        error instanceof Error ? error.message : "Ошибка сохранения заметки"
      );
    } finally {
      setSaving(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) {
      e.preventDefault();
      handleSave();
    }
  };

  return (
    <div className="space-y-3">
      <Select
        value={selectedProjectId ?? undefined}
        onValueChange={(val) => setSelectedProjectId(val as number)}
      >
        <SelectTrigger className="w-full">
          <SelectValue placeholder="Выберите проект" />
        </SelectTrigger>
        <SelectContent>
          {projects.map((p) => (
            <SelectItem key={p.id} value={p.id}>
              <span className="flex items-center gap-2">
                {p.color && (
                  <span
                    className="inline-block h-2.5 w-2.5 rounded-full"
                    style={{ backgroundColor: p.color }}
                  />
                )}
                {p.name}
              </span>
            </SelectItem>
          ))}
        </SelectContent>
      </Select>

      <div className="relative">
        <textarea
          ref={textareaRef}
          value={content}
          onChange={(e) => {
            setContent(e.target.value);
            adjustHeight();
          }}
          onKeyDown={handleKeyDown}
          placeholder="Опишите что сделали, что планируете, дедлайны..."
          className="flex w-full rounded-lg border border-input bg-transparent px-3 py-3 text-base transition-colors outline-none placeholder:text-muted-foreground focus-visible:border-ring focus-visible:ring-3 focus-visible:ring-ring/50 md:text-sm"
          style={{ minHeight: "80px", resize: "none", fieldSizing: "content" } as React.CSSProperties}
        />
      </div>

      <div className="flex justify-end">
        <Button
          onClick={handleSave}
          disabled={!canSave || saving}
          size="sm"
        >
          {saving ? "Сохранение..." : "Сохранить"}
        </Button>
      </div>
    </div>
  );
}
