// Disputes Gateway, banker side: only a member of the "banker" group may record an approval.
// The agent forwards the CUSTOMER's token, so no agent (and no injected memo) can call this.
permit(
  principal is AgentCore::OAuthUser,
  action == AgentCore::Action::"disputes___human_approval",
  resource == AgentCore::Gateway::"__GATEWAY_ARN__"
) when {
  principal.hasTag("cognito:groups") &&
  principal.getTag("cognito:groups") like "*\"banker\"*"
};
