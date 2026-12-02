import {copyFileSync} from "node:fs";
copyFileSync(new URL("../src/schema.d.ts",import.meta.url),new URL("../dist/schema.d.ts",import.meta.url));
copyFileSync(new URL("../src/consent.css",import.meta.url),new URL("../dist/consent.css",import.meta.url));
