import { notFound } from "next/navigation"
import { Header } from "@/components/header"
import { DecisionDetail } from "@/components/decisions/decision-detail"
import { mockDecisions } from "@/lib/mock-data"

interface DecisionPageProps {
  params: Promise<{ id: string }>
}

export default async function DecisionPage({ params }: DecisionPageProps) {
  const { id } = await params
  const decision = mockDecisions.find((d) => d.id === id)

  if (!decision) {
    notFound()
  }

  return (
    <>
      <Header
        title="Decision Details"
        description="View AI decision explainability and evidence"
      />
      <main className="flex-1 p-6">
        <DecisionDetail decision={decision} />
      </main>
    </>
  )
}
