"use client";

import { ProjectGrid } from "@/components/projects/project-grid";

export default function ProjectsPage() {
  return (
    <div>
      <h1 className="mb-6 text-2xl font-semibold tracking-tight">Проекты</h1>
      <ProjectGrid />
    </div>
  );
}
