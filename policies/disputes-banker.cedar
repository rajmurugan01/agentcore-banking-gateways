// Disputes Gateway, banker side: a member of the "banker" group may read any customer's dispute and refund.
// This permit has no owner check on purpose. It is safe only with disputes-refund-needs-approval.cedar
// alongside it: the lint refuses this permit unless that forbid is present.
permit(
  principal is AgentCore::OAuthUser,
  action in [
    AgentCore::Action::"disputes___get_disputed_transaction",
    AgentCore::Action::"disputes___refund"
  ],
  resource == AgentCore::Gateway::"__GATEWAY_ARN__"
) when {
  principal.hasTag("cognito:groups") &&
  principal.getTag("cognito:groups") like "*\"banker\"*"
};
