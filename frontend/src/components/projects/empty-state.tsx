"use client";

import { Plus } from "lucide-react";
import { Button } from "@/components/ui/button";

interface EmptyStateProps {
  onCreateClick: () => void;
}

export function EmptyState({ onCreateClick }: EmptyStateProps) {
  return (
    <div className="flex flex-col items-center justify-center py-24 text-center">
      <div className="mb-4 rounded-full bg-muted p-4">
        <Plus className="h-8 w-8 text-muted-foreground" />
      </div>
      <h2 className="mb-2 text-lg font-medium">Создайте первый проект</h2>
      <p className="mb-6 max-w-sm text-sm text-muted-foreground">
        Проекты помогают организовать заметки и задачи. Начните с создания
        первого проекта.
      </p>
      <Button onClick={onCreateClick}>
        <Plus className="mr-2 h-4 w-4" />
        Новый проект
      </Button>
    </div>
  );
}
