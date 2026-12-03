import { useCallback, useEffect, useState, type FormEvent } from "react"
import { Check, Moon, RotateCcw, Sun, Trash2 } from "lucide-react"

import { appConfig } from "@/app.config"
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Skeleton } from "@/components/ui/skeleton"

type Entry = { id: string; name: string; done: boolean }
type State = { status: "loading" } | { status: "error"; message: string } | { status: "ready"; entries: Entry[] }

const STORAGE_KEY = "entries"

function readEntries(): Promise<Entry[]> {
  return new Promise((resolve, reject) => {
    setTimeout(() => {
      try {
        const raw = localStorage.getItem(STORAGE_KEY)
        const parsed: unknown = raw ? JSON.parse(raw) : []
        if (!Array.isArray(parsed)) throw new Error("saved list is not a list")
        resolve(parsed as Entry[])
      } catch (err) {
        reject(err instanceof Error ? err : new Error(String(err)))
      }
    }, 150)
  })
}

function useEntries() {
  const [state, setState] = useState<State>({ status: "loading" })
  const load = useCallback(() => {
    setState({ status: "loading" })
    readEntries().then(
      (entries) => setState({ status: "ready", entries }),
      (err: Error) => setState({ status: "error", message: err.message }),
    )
  }, [])
  useEffect(load, [load])
  const save = (entries: Entry[]) => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(entries))
    setState({ status: "ready", entries })
  }
  return { state, load, save }
}

function ThemeToggle() {
  const [dark, setDark] = useState(() => document.documentElement.classList.contains("dark"))
  const toggle = () => {
    const next = !dark
    document.documentElement.classList.toggle("dark", next)
    try {
      localStorage.setItem("theme", next ? "dark" : "light")
    } catch {
      /* private mode: the choice lasts until reload */
    }
    setDark(next)
  }
  return (
    <Button variant="ghost" onClick={toggle}>
      {dark ? <Sun aria-hidden /> : <Moon aria-hidden />}
      {dark ? "Light mode" : "Dark mode"}
    </Button>
  )
}

function EntryList() {
  const { state, load, save } = useEntries()
  const [name, setName] = useState("")
  const item = appConfig.item

  const add = (event: FormEvent) => {
    event.preventDefault()
    const clean = name.trim()
    if (!clean || state.status !== "ready") return
    save([...state.entries, { id: crypto.randomUUID(), name: clean, done: false }])
    setName("")
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Your {item}s</CardTitle>
        <CardDescription>Add one, tick it off when it is done.</CardDescription>
      </CardHeader>
      <CardContent className="flex flex-col gap-gap">
        <form onSubmit={add} className="flex flex-col gap-2">
          <Label htmlFor="new-entry">New {item}</Label>
          <div className="flex gap-2">
            <Input
              id="new-entry"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder={`Name of the ${item}`}
              autoComplete="off"
            />
            <Button type="submit" disabled={state.status !== "ready" || !name.trim()}>
              Add {item}
            </Button>
          </div>
        </form>

        {state.status === "loading" && (
          <div className="flex flex-col gap-2" role="status" aria-busy="true" aria-label={`Loading your ${item}s`}>
            <Skeleton className="h-tap w-full" />
            <Skeleton className="h-tap w-full" />
            <Skeleton className="h-tap w-3/4" />
          </div>
        )}

        {state.status === "error" && (
          <Alert variant="destructive">
            <AlertTitle>Your {item}s could not be loaded</AlertTitle>
            <AlertDescription>
              <p>{state.message}</p>
              <Button variant="outline" onClick={load}>
                <RotateCcw aria-hidden />
                Try again
              </Button>
            </AlertDescription>
          </Alert>
        )}

        {state.status === "ready" && state.entries.length === 0 && (
          <div className="flex flex-col items-start gap-2 rounded-md border border-dashed border-border p-inset">
            <p className="font-medium">No {item}s yet</p>
            <p className="text-muted-foreground">Type a name above and choose “Add {item}”.</p>
          </div>
        )}

        {state.status === "ready" && state.entries.length > 0 && (
          <ul className="flex flex-col divide-y divide-border">
            {state.entries.map((entry) => (
              <li key={entry.id} className="flex min-h-tap items-center gap-2 py-1">
                <Button
                  variant={entry.done ? "default" : "outline"}
                  size="icon"
                  aria-pressed={entry.done}
                  aria-label={`Done: ${entry.name}`}
                  onClick={() =>
                    save(state.entries.map((e) => (e.id === entry.id ? { ...e, done: !e.done } : e)))
                  }
                >
                  <Check aria-hidden />
                </Button>
                <span className={entry.done ? "flex-1 text-muted-foreground line-through" : "flex-1"}>
                  {entry.name}
                </span>
                <Button
                  variant="ghost"
                  size="icon"
                  aria-label={`Delete ${entry.name}`}
                  onClick={() => save(state.entries.filter((e) => e.id !== entry.id))}
                >
                  <Trash2 aria-hidden />
                </Button>
              </li>
            ))}
          </ul>
        )}
      </CardContent>
    </Card>
  )
}

export default function App() {
  return (
    <div className="min-h-dvh bg-background text-foreground">
      <header className="sticky top-0 z-10 border-b border-border bg-background">
        <div className="mx-auto flex max-w-2xl items-center justify-between gap-gap px-inset py-2">
          <h1 className="text-xl font-semibold">{appConfig.name}</h1>
          <ThemeToggle />
        </div>
      </header>
      <main className="mx-auto flex max-w-2xl flex-col gap-section px-inset py-inset">
        <EntryList />
      </main>
    </div>
  )
}
