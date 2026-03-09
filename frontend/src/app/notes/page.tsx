"use client";

import { Suspense, useRef, useState, useEffect } from "react";
import { useSearchParams } from "next/navigation";
import { api } from "@/lib/api";
import { NoteInput } from "@/components/notes/note-input";
import { NoteList, type NoteListHandle } from "@/components/notes/note-list";

function NotesContent() {
  const searchParams = useSearchParams();
  const projectIdParam = searchParams.get("project");
  const projectId = projectIdParam ? Number(projectIdParam) : undefined;

  const [projectName, setProjectName] = useState<string | null>(null);
  const noteListRef = useRef<NoteListHandle>(null);

  useEffect(() => {
    if (projectId) {
      api.projects.list().then((projects) => {
        const project = projects.find((p) => p.id === projectId);
        if (project) {
          setProjectName(project.name);
        }
      });
    }
  }, [projectId]);

  const handleSaved = () => {
    noteListRef.current?.refresh();
  };

  return (
    <div className="space-y-8">
      <h1 className="text-2xl font-semibold tracking-tight">
        {projectId && projectName
          ? `Заметки: ${projectName}`
          : "Заметки"}
      </h1>

      <NoteInput projectId={projectId} onSaved={handleSaved} />

      <div className="border-t border-border pt-6">
        <NoteList ref={noteListRef} projectId={projectId} />
      </div>
    </div>
  );
}

export default function NotesPage() {
  return (
    <Suspense
      fallback={
        <div className="space-y-8">
          <div className="h-8 w-32 animate-pulse rounded bg-muted" />
          <div className="h-32 animate-pulse rounded-lg bg-muted" />
          <div className="space-y-3">
            {[1, 2, 3].map((i) => (
              <div key={i} className="h-24 animate-pulse rounded-lg bg-muted" />
            ))}
          </div>
        </div>
      }
    >
      <NotesContent />
    </Suspense>
  );
}
