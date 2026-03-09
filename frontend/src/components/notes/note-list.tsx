"use client";

import { useState, useEffect, useCallback, useImperativeHandle, forwardRef } from "react";
import { toast } from "sonner";
import { api } from "@/lib/api";
import type { Note } from "@/types";
import { NoteItem } from "./note-item";

interface NoteListProps {
  projectId?: number;
}

export interface NoteListHandle {
  refresh: () => void;
}

export const NoteList = forwardRef<NoteListHandle, NoteListProps>(
  function NoteList({ projectId }, ref) {
    const [notes, setNotes] = useState<Note[]>([]);
    const [loading, setLoading] = useState(true);

    const fetchNotes = useCallback(async () => {
      try {
        const data = await api.notes.list(projectId);
        setNotes(data);
      } catch (error) {
        toast.error(
          error instanceof Error
            ? error.message
            : "Не удалось загрузить заметки"
        );
      } finally {
        setLoading(false);
      }
    }, [projectId]);

    useEffect(() => {
      fetchNotes();
    }, [fetchNotes]);

    useImperativeHandle(ref, () => ({
      refresh: fetchNotes,
    }));

    if (loading) {
      return (
        <div className="space-y-3">
          {[1, 2, 3].map((i) => (
            <div
              key={i}
              className="h-24 animate-pulse rounded-lg bg-muted"
            />
          ))}
        </div>
      );
    }

    if (notes.length === 0) {
      return (
        <div className="py-12 text-center">
          <p className="text-muted-foreground">
            {projectId
              ? "Нет заметок для этого проекта"
              : "Заметок пока нет. Напишите первую!"}
          </p>
        </div>
      );
    }

    return (
      <div className="space-y-3">
        {notes.map((note) => (
          <NoteItem
            key={note.id}
            note={note}
            onUpdated={fetchNotes}
            onDeleted={fetchNotes}
          />
        ))}
      </div>
    );
  }
);
