// From shadcn/ui (MIT, Copyright (c) 2023 shadcn), apps/v4/registry/new-york-v4/ui/button.tsx at c1ead5c925.
// Modified for the design kit: every tappable size is at least 44px (h-control / size-tap), hover and focus use
// the kit's own scale steps instead of opacity mixes, no colour outside the kit's roles is used, and every padding
// and gap is on the kit's spacing scale (4/8/16/20/24px...: no 12px or 10px steps).
import * as React from "react"
import { cva, type VariantProps } from "class-variance-authority"
import { Slot } from "radix-ui"

import { cn } from "@/lib/utils"

const buttonVariants = cva(
  "inline-flex shrink-0 items-center justify-center gap-2 rounded-md text-md font-medium whitespace-nowrap transition-colors duration-100 ease-standard outline-none focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring disabled:pointer-events-none disabled:opacity-50 aria-invalid:outline-destructive [&_svg]:pointer-events-none [&_svg]:shrink-0 [&_svg:not([class*='size-'])]:size-5",
  {
    variants: {
      variant: {
        default: "bg-primary text-primary-foreground hover:bg-primary-10",
        destructive: "bg-destructive text-destructive-foreground hover:bg-danger-10",
        outline: "border border-input bg-background text-foreground hover:bg-accent hover:text-accent-foreground",
        secondary: "bg-secondary text-secondary-foreground hover:bg-neutral-5",
        ghost: "text-foreground hover:bg-accent hover:text-accent-foreground",
        link: "text-link underline-offset-4 hover:underline",
      },
      size: {
        default: "h-control px-4",
        sm: "min-h-tap gap-1 px-4",
        lg: "h-control px-6 has-[>svg]:px-4",
        icon: "size-tap",
      },
    },
    defaultVariants: {
      variant: "default",
      size: "default",
    },
  },
)

function Button({
  className,
  variant = "default",
  size = "default",
  asChild = false,
  ...props
}: React.ComponentProps<"button"> &
  VariantProps<typeof buttonVariants> & {
    asChild?: boolean
  }) {
  const Comp = asChild ? Slot.Root : "button"

  return (
    <Comp
      data-slot="button"
      data-variant={variant}
      data-size={size}
      className={cn(buttonVariants({ variant, size, className }))}
      {...props}
    />
  )
}

export { Button, buttonVariants }
