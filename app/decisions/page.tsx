import { Header } from "@/components/header"
import { DecisionsTable } from "@/components/decisions/decisions-table"

export default function DecisionsPage() {
  return (
    <>
      <Header
        title="AI Decisions"
        description="View and manage all AI-generated healthcare decisions"
      />
      <main className="flex-1 p-6">
        <DecisionsTable />
      </main>
    </>
  )
}
