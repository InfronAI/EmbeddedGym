"""Harbor 0.28 adapters that resume FIR optimization after a clean return."""

import asyncio

from harbor.agents.installed.claude_code import ClaudeCode
from harbor.agents.installed.codex import Codex

# downloads.claude.ai is unreachable from this host's containers; the npm
# registry is reachable, so install the CLI from there instead.
CLAUDE_CODE_NPM_VERSION = "2.1.337"

CONTINUE = (
    "There is still time in this FIR optimization trial. Continue the same "
    "experiment from your best measured pair. Try and measure a fresh "
    "hypothesis with fir-bench and retain the best correct sources in /app. "
    "Keep experimenting until Harbor ends the trial."
)


class ContinueOptimization:
    async def run(self, instruction, environment, context):
        # BaseInstalledAgent.resume sets _resume and calls self.run again.
        if self._resume or self._load:
            return await super().run(instruction, environment, context)

        resumptions = 0
        try:
            await super().run(instruction, environment, context)
            # Harbor owns the wall-clock timeout and grades the saved files
            # on AgentTimeoutError. A failed agent call propagates normally.
            while True:
                await asyncio.sleep(1)
                resumptions += 1
                await super().resume(CONTINUE, environment, context)
        finally:
            if context.metadata is None:
                context.metadata = {}
            context.metadata["optimization_resumptions"] = resumptions


class ContinuousCodex(ContinueOptimization, Codex):
    """Continue the same Codex session after a clean return."""


class ContinuousClaudeCode(ContinueOptimization, ClaudeCode):
    """Continue the same Claude Code session after a clean return."""


class NpmClaudeCode(ClaudeCode):
    """Install Claude Code from the npm registry.

    The stock installer fetches downloads.claude.ai, which is not reachable
    from this host's containers. The npm package ships the same CLI and is
    served from registry.npmjs.org, which the egress allowlist already permits.
    """

    async def install(self, environment):
        if await self.is_requested_version_installed(environment):
            return
        await self.ensure_system_dependencies(
            environment, ("curl", "bash", "nodejs", "npm", "procps")
        )
        version = self._version or CLAUDE_CODE_NPM_VERSION
        await self.exec_as_root(
            environment,
            command=(
                f"npm install -g @anthropic-ai/claude-code@{version} && "
                "claude --version"
            ),
        )
        self._version = version


class ContinuousNpmClaudeCode(ContinueOptimization, NpmClaudeCode):
    """npm-installed Claude Code that keeps optimizing after a clean return."""
