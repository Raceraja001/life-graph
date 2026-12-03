// From shadcn/ui (MIT, Copyright (c) 2023 shadcn), apps/v4/registry/new-york-v4/ui/label.tsx at c1ead5c925.
// Modified for the design kit: every tappable size is at least 44px (h-control / size-tap), hover and focus use
// the kit's own scale steps instead of opacity mixes, and no colour outside the kit's roles is used.
import * as React from "react"
import { Label as LabelPrimitive } from "radix-ui"

import { cn } from "@/lib/utils"

function Label({ className, ...props }: React.ComponentProps<typeof LabelPrimitive.Root>) {
  return (
    <LabelPrimitive.Root
      data-slot="label"
      className={cn(
        "flex items-center gap-2 text-md leading-tight font-medium select-none peer-disabled:cursor-not-allowed peer-disabled:opacity-50",
        className,
      )}
      {...props}
    />
  )
}

export { Label }
