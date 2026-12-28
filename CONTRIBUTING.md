# Contributing

Welcome. This repository is open to contributors across frontend, backend, infrastructure, QA, security, product, design, documentation, and other engineering disciplines. You do not need to specialise in a particular technology area to contribute.

## Start here

1. Read [AGENTS.md](AGENTS.md) for the repository-wide working agreement.
2. Read the [architecture overview](docs/architecture/overview.md) and relevant module contracts.
3. Check the [master roadmap](docs/roadmap/master-plan.md) and existing issues before starting work.
4. Confirm the user outcome, acceptance criteria, and scope before making a significant change.

## Contribution expectations

- Keep changes focused, reviewable, and consistent with existing patterns.
- Discuss significant architectural changes before implementation.
- Add or update tests for behaviour, validation, access boundaries, and failure cases.
- Update documentation, examples, migrations, and deployment guidance when behaviour changes.
- Never commit credentials, tokens, private keys, customer data, or production database dumps.
- Explain security, tenancy, compatibility, performance, and operational implications.
- Do not claim a feature or check is complete without evidence.

## Development workflow

1. Create a branch for work that needs review.
2. Inspect existing code and run relevant baseline checks.
3. Implement the smallest complete change that meets the acceptance criteria.
4. Run applicable formatting, lint, type, test, migration, and build checks.
5. Review the final diff and update the roadmap status.
6. Open a pull request with context, implementation notes, tests, risks, and screenshots or API examples where useful.

Use concise imperative commit messages, such as `Add workspace invitation flow`.

## Pull request checklist

- [ ] Acceptance criteria are clear and met.
- [ ] Tests cover important success and failure paths.
- [ ] Permission and tenant-isolation checks are included where relevant.
- [ ] No secrets or private data are included.
- [ ] Documentation and configuration examples are updated.
- [ ] Migrations and deployment impact are documented.
- [ ] CI results and any unrun checks are stated honestly.
- [ ] Roadmap status reflects the actual implementation.
