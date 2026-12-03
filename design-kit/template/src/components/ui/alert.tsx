// From shadcn/ui (MIT, Copyright (c) 2023 shadcn), apps/v4/registry/new-york-v4/ui/alert.tsx at c1ead5c925.
// Modified for the design kit: every tappable size is at least 44px (h-control / size-tap), hover and focus use
// the kit's own scale steps instead of opacity mixes, no colour outside the kit's roles is used, and every padding
// and gap is on the kit's spacing scale (4/8/16/20/24px...: no 12px or 10px steps).
import * as React from "react"
import { cva, type VariantProps } from "class-variance-authority"

import { cn } from "@/lib/utils"

const alertVariants = cva(
  "relative grid w-full grid-cols-[0_1fr] items-start gap-y-1 rounded-lg border p-4 text-md has-[>svg]:grid-cols-[1.25rem_1fr] has-[>svg]:gap-x-2 [&>svg]:size-5 [&>svg]:text-current",
  {
    variants: {
      variant: {
        default: "border-border bg-card text-card-foreground",
        destructive: "border-destructive bg-card text-destructive [&>svg]:text-current",
      },
    },
    defaultVariants: {
      variant: "default",
    },
  },
)

function Alert({ className, variant, ...props }: React.ComponentProps<"div"> & VariantProps<typeof alertVariants>) {
  return <div data-slot="alert" role="alert" className={cn(alertVariants({ variant }), className)} {...props} />
}

function AlertTitle({ className, ...props }: React.ComponentProps<"div">) {
  return <div data-slot="alert-title" className={cn("col-start-2 font-medium", className)} {...props} />
}

function AlertDescription({ className, ...props }: React.ComponentProps<"div">) {
  return (
    <div
      data-slot="alert-description"
      className={cn("col-start-2 grid justify-items-start gap-2 text-md text-card-foreground", className)}
      {...props}
    />
  )
}

export { Alert, AlertTitle, AlertDescription }
