export default {
  serverExternalPackages: ['pg', '@aws-amplifygen3/db-js'],
  // `next dev` no debe escribir en AGENTS.md, que es el contrato de los agentes (spec 0103).
  agentRules: false,
  experimental: { agentUpgrade: false },
};
