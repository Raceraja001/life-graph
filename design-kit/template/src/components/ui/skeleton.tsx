// From shadcn/ui (MIT, Copyright (c) 2023 shadcn), apps/v4/registry/new-york-v4/ui/skeleton.tsx at c1ead5c925.
// Modified for the design kit: every tappable size is at least 44px (h-control / size-tap), hover and focus use
// the kit's own scale steps instead of opacity mixes, and no colour outside the kit's roles is used.
import * as React from "react"

import { cn } from "@/lib/utils"

function Skeleton({ className, ...props }: React.ComponentProps<"div">) {
  return <div data-slot="skeleton" className={cn("animate-pulse rounded-md bg-muted", className)} {...props} />
}

export { Skeleton }
