// Disputes Gateway, customer side: read only the signed-in customer's own disputes. A customer token cannot
// refund: refund is banker-only (disputes-banker.cedar), gated by disputes-refund-needs-approval.cedar.
permit(
  principal is AgentCore::OAuthUser,
  action == AgentCore::Action::"disputes___get_disputed_transaction",
  resource == AgentCore::Gateway::"__GATEWAY_ARN__"
) when {
  principal.hasTag("username") &&
  context.input.customer_id == principal.getTag("username")
};
