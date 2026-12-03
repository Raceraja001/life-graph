// From shadcn/ui (MIT, Copyright (c) 2023 shadcn), apps/v4/lib/utils.ts at c1ead5c925.
// Modified: tailwind-merge is told the design kit's own size names, so `text-md` (a font size) and
// `text-card-foreground` (a colour) are not merged away as if they were the same utility.
import { clsx, type ClassValue } from "clsx"
import { extendTailwindMerge } from "tailwind-merge"

const twMerge = extendTailwindMerge({
  extend: {
    theme: {
      text: ["md"],
      spacing: ["gap", "inset", "section", "tap", "control"],
    },
  },
})

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}
