# Factorio tools

One public git monorepo for local Factorio helpers: [AutomatedBilling/factorio-tools](https://github.com/AutomatedBilling/factorio-tools). Each tool lives in its own folder. New tools go here instead of getting a separate repo.

These tools are AI-first. An agent is expected to add the programs, subjects, and checks a new asset needs. Do not stop at a one-off picture, and do not hand-edit the output.

## Tools

- [iconographer](./iconographer) — Python tool for original 64×64 item icons
- [spritemill](./spritemill) — 3D models to Factorio entity sprites. First proof is an iron crate.
- [atlas](./atlas) — Gate browser for reviewing Factorio items, buildings, and technologies

Run a tool from its folder:

```
py -3 make.py
```
