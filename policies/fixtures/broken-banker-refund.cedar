// BROKEN on purpose (lint fixture, never deployed): the banker check is put on refund instead of
// human_approval, so any banker could refund any customer with no owner check. The lint must fail this.
permit(
  principal is AgentCore::OAuthUser,
  action == AgentCore::Action::"disputes___refund",
  resource == AgentCore::Gateway::"__GATEWAY_ARN__"
) when {
  principal.hasTag("cognito:groups") &&
  principal.getTag("cognito:groups") like "*\"banker\"*"
};
