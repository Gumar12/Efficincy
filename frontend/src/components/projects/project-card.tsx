"use client";

import { useRouter } from "next/navigation";
import { Pencil, Trash2, Star } from "lucide-react";
import { toast } from "sonner";
import { Card, CardContent, CardHeader } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { api } from "@/lib/api";
import type { Project } from "@/types";

interface ProjectCardProps {
  project: Project;
  onEdit: (project: Project) => void;
  onRefresh: () => void;
}

function formatRelativeDate(dateStr: string | null): string | null {
  if (!dateStr) return null;
  const date = new Date(dateStr);
  const now = new Date();
  const diffMs = now.getTime() - date.getTime();
  const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24));

  if (diffDays === 0) return "сегодня";
  if (diffDays === 1) return "вчера";
  if (diffDays < 7) return `${diffDays} дн. назад`;
  if (diffDays < 30) return `${Math.floor(diffDays / 7)} нед. назад`;
  return `${Math.floor(diffDays / 30)} мес. назад`;
}

export function ProjectCard({ project, onEdit, onRefresh }: ProjectCardProps) {
  const router = useRouter();

  const handleSelectToday = async (e: React.MouseEvent) => {
    e.stopPropagation();
    try {
      await api.projects.selectToday(project.id);
      onRefresh();
    } catch (error) {
      toast.error(
        error instanceof Error ? error.message : "Ошибка выбора проекта"
      );
    }
  };

  const handleDelete = async () => {
    if (!window.confirm(`Удалить проект "${project.name}"?`)) return;
    try {
      await api.projects.delete(project.id);
      toast.success("Проект удалён");
      onRefresh();
    } catch (error) {
      toast.error(
        error instanceof Error ? error.message : "Ошибка удаления проекта"
      );
    }
  };

  const handleCardClick = () => {
    router.push(`/notes?project=${project.id}`);
  };

  const relativeDate = formatRelativeDate(project.last_note_at);

  return (
    <Card
      className={cn(
        "relative cursor-pointer transition-all duration-200 hover:shadow-md",
        project.is_selected_today
          ? "ring-2 ring-blue-500 shadow-sm"
          : "opacity-75 hover:opacity-100"
      )}
      onClick={handleCardClick}
    >
      {/* Color stripe */}
      {project.color && (
        <div
          className="absolute top-0 left-0 right-0 h-1 rounded-t-lg"
          style={{ backgroundColor: project.color }}
        />
      )}

      <CardHeader className="pb-2 pt-4">
        <div className="flex items-start justify-between">
          <h3 className="text-base font-semibold leading-tight pr-24">
            {project.name}
          </h3>
          <div className="absolute right-3 top-3 flex gap-1">
            <Button
              variant="ghost"
              size="icon"
              className={cn(
                "h-7 w-7",
                project.is_selected_today
                  ? "text-blue-500 hover:text-blue-600"
                  : "text-muted-foreground hover:text-blue-500"
              )}
              onClick={handleSelectToday}
              title={project.is_selected_today ? "Убрать из сегодня" : "Выбрать на сегодня"}
            >
              <Star
                className={cn(
                  "h-3.5 w-3.5",
                  project.is_selected_today && "fill-current"
                )}
              />
            </Button>
            <Button
              variant="ghost"
              size="icon"
              className="h-7 w-7 text-muted-foreground hover:text-foreground"
              onClick={(e) => {
                e.stopPropagation();
                onEdit(project);
              }}
            >
              <Pencil className="h-3.5 w-3.5" />
            </Button>
            <Button
              variant="ghost"
              size="icon"
              className="h-7 w-7 text-muted-foreground hover:text-destructive"
              onClick={(e) => {
                e.stopPropagation();
                handleDelete();
              }}
            >
              <Trash2 className="h-3.5 w-3.5" />
            </Button>
          </div>
        </div>
      </CardHeader>

      <CardContent className="pb-4">
        {project.description && (
          <p className="mb-3 text-sm text-muted-foreground line-clamp-2">
            {project.description}
          </p>
        )}
        <div className="flex items-center gap-3 text-xs text-muted-foreground">
          <span
            className="hover:text-foreground hover:underline cursor-pointer"
            onClick={(e) => {
              e.stopPropagation();
              router.push(`/notes?project=${project.id}`);
            }}
          >
            {project.notes_count}{" "}
            {project.notes_count === 1
              ? "заметка"
              : project.notes_count >= 2 && project.notes_count <= 4
                ? "заметки"
                : "заметок"}
          </span>
          {relativeDate && <span>{relativeDate}</span>}
        </div>
      </CardContent>
    </Card>
  );
}
