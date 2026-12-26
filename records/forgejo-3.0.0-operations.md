# Forgejo 3.0.0 operation results

[Test environment, access review and limits](forgejo-3.0.0.md) · [Operation definitions](https://github.com/wormation/plugin-forgejo/blob/v3.0.0/OPERATIONS.md)

All 454 operations passed against Forgejo 17.0.4. The instance actor also passed on
15.0.2. The tables group results by node kind and give the API operation ID.
A selector in parentheses identifies a different name saved in the draft.
For reads, a match includes the item count, order and identifying fields.
A GET after a write is the independent check of the change in Forgejo.
For a removal, the expected result can be a 404 or a list without the removed item.

Two yes/no checks returned HTTP 404. The membership was private
(`orgIsPublicMember`) and the pull request was open (`repoPullRequestIsMerged`).
Both actions returned `false` as expected. A missing repository is a separate
error case in the [test record](forgejo-3.0.0.md#results).

Bundle SHA-256: `83325afd4335fbb8b05cc40410cf0d7eab7202f1304c0311b128e82e820c26f0`.

## Operations

### `forgejo.access` (18 passed)

| Method | Operation | Observed result |
|---|---|---|
| POST | `acceptRepoTransfer` | HTTP 202; GET 200 confirmed new owner |
| POST | `rejectRepoTransfer` | HTTP 200; GET 200 confirmed transfer withdrawn |
| PUT | `repoAddCollaborator` | HTTP 204; GET 204 confirmed collaborator |
| PUT | `repoAddTeam` | HTTP 204; GET 200 confirmed assigned team |
| GET | `repoCheckCollaborator` | HTTP 204, 1 matching row |
| GET | `repoCheckTeam` | HTTP 200, 1 matching row |
| POST | `repoCreateKey` | HTTP 201; GET 200 confirmed public key |
| DELETE | `repoDeleteCollaborator` | HTTP 204; GET 404 confirmed collaborator removed |
| DELETE | `repoDeleteHook` | HTTP 204; GET 404 confirmed hook deleted |
| DELETE | `repoDeleteKey` | HTTP 204; GET 200 confirmed key revoked |
| DELETE | `repoDeleteTeam` | HTTP 204; GET 404 confirmed team unassigned |
| GET | `repoGetKey` | HTTP 200, 1 matching row |
| GET | `repoGetRepoPermissions` | HTTP 200, 1 matching row |
| GET | `repoListCollaborators` | HTTP 200, 1 matching row |
| GET | `repoListKeys` | HTTP 200, 1 matching row |
| GET | `repoListTeams` | HTTP 200, 1 matching row |
| POST | `repoTestHook` | Peer recorded test POST |
| POST | `repoTransfer` | HTTP 201; GET 200 confirmed pending transfer |

### `forgejo.accounts` (10 passed)

| Method | Operation | Observed result |
|---|---|---|
| POST | `adminCreateOrg` | HTTP 201; GET 200 confirmed organization |
| POST | `adminCreatePublicKey` | HTTP 201; GET 200 confirmed public key |
| POST | `adminCreateRepo` | HTTP 201; GET 200 confirmed repository |
| DELETE | `adminDeleteUser` | HTTP 204; GET 404 confirmed deleted user |
| DELETE | `adminDeleteUserAccessToken` | HTTP 204; GET 200 confirmed token revoked |
| DELETE | `adminDeleteUserEmails` | HTTP 204; GET 200 confirmed secondary address removed |
| DELETE | `adminDeleteUserPublicKey` | HTTP 204; GET 200 confirmed key revoked |
| GET | `adminListUserEmails` | HTTP 200, 1 matching row |
| POST | `adminRenameUser` | HTTP 204; GET 200 confirmed renamed user |
| GET | `adminSearchUsers` | HTTP 200, 4 matching rows |

### `forgejo.actions` (14 passed)

| Method | Operation | Observed result |
|---|---|---|
| GET | `ActionRun` | HTTP 200, 1 matching row |
| POST | `CancelActionRun` | HTTP 204; GET 200 confirmed cancelled run |
| DELETE | `DeleteActionArtifact` | HTTP 204; GET 404 confirmed artifact deleted |
| DELETE | `DeleteActionRun` | HTTP 204; GET 404 confirmed run deleted |
| POST | `DispatchWorkflow` | HTTP 204; GET 200 confirmed workflow run |
| GET | `GetActionArtifact` | HTTP 200, 1 matching row |
| GET | `ListActionArtifacts` | HTTP 200, 1 matching row |
| GET | `ListActionRunArtifacts` | HTTP 200, 1 matching row |
| GET | `ListActionRunJobs` | HTTP 200, 1 matching row |
| GET | `ListActionTasks` | HTTP 200, 2 matching rows |
| POST | `RerunActionRun` | HTTP 204; GET 200 confirmed run requeued |
| GET | `repoGetActionJob` | HTTP 200, 1 matching row |
| GET | `repoGetActionJobLogs` | HTTP 200, 1 matching row |
| POST | `repoRerunActionJob` | HTTP 204; GET 200 confirmed job requeued |

### `forgejo.activity` (18 passed)

| Method | Operation | Observed result |
|---|---|---|
| PUT | `repoAddFlag` | HTTP 204; GET 200 confirmed checked flag |
| PUT | `repoAddTopic` | HTTP 204; GET 200 confirmed topic |
| GET | `repoCheckFlag` | HTTP 204, 1 matching row |
| DELETE | `repoDeleteAllFlags` | HTTP 204; GET 200 confirmed no flags |
| DELETE | `repoDeleteFlag` | HTTP 204; GET 200 confirmed flag removed |
| DELETE | `repoDeleteTopic` | HTTP 204; GET 200 confirmed topic removed |
| GET | `repoGetAssignees` | HTTP 200, 2 matching rows |
| GET | `repoGetReviewers` | HTTP 200, 2 matching rows |
| GET | `repoListFlags` | HTTP 200, 1 matching row |
| GET | `repoListPinnedIssues` | HTTP 200, 1 matching row |
| GET | `repoListStargazers` | HTTP 200, 1 matching row |
| GET | `repoListSubscribers` | HTTP 200, 1 matching row |
| GET | `repoListTopics` | HTTP 200, 1 matching row |
| PUT | `repoReplaceAllFlags` | HTTP 204; GET 200 confirmed review flag |
| GET | `repoTrackedTimes` | HTTP 200, 1 matching row |
| PUT | `repoUpdateTopics` | HTTP 204; GET 200 confirmed topics replaced |
| GET | `topicSearch` | HTTP 200, 1 matching row |
| GET | `userTrackedTimes` | HTTP 200, 1 matching row |

### `forgejo.admin` (14 passed)

| Method | Operation | Observed result |
|---|---|---|
| POST | `adminAdoptRepository` | HTTP 204; GET 200 confirmed adopted repository |
| GET | `adminCronList` | HTTP 200, 30 matching rows |
| POST | `adminCronRun` | HTTP 204; GET 200 confirmed health check started |
| DELETE | `adminDeleteHook` | HTTP 204; GET 404 confirmed hook deleted |
| DELETE | `adminDeleteUnadoptedRepository` | HTTP 204; GET 200 confirmed no remaining repositories |
| GET | `adminGetActionRunJobs` | HTTP 200, 1 matching row |
| GET | `adminGetAllEmails` | HTTP 200, 4 matching rows |
| GET | `adminGetAllOrgs` | HTTP 200, 2 matching rows |
| GET | `adminSearchEmails` | HTTP 200, 4 matching rows |
| GET | `adminSearchRunJobs` | HTTP 200, 1 matching row |
| GET | `adminUnadoptedList` | HTTP 200, 2 matching rows |
| DELETE | `deleteAdminRunner` | HTTP 204; GET 404 confirmed runner removed |
| GET | `getAdminRunner` | HTTP 200, 1 matching row |
| GET | `getAdminRunners` | HTTP 200, 1 matching row |

### `forgejo.branches` (16 passed)

| Method | Operation | Observed result |
|---|---|---|
| GET | `GetAnnotatedTag` | HTTP 200, 1 matching row |
| POST | `createFork` | HTTP 202; GET 200 confirmed fork of team/site |
| GET | `listForks` | HTTP 200, 1 matching row |
| POST | `repoCreateBranch` | HTTP 201; GET 200 confirmed branch |
| POST | `repoCreateTag` | HTTP 201; GET 200 confirmed tag |
| DELETE | `repoDeleteBranch` | HTTP 204; GET 404 confirmed branch removed |
| DELETE | `repoDeleteTag` | HTTP 204; GET 404 confirmed tag removed |
| GET | `repoGetBranch` | HTTP 200, 1 matching row |
| GET | `repoGetTag` | HTTP 200, 1 matching row |
| GET | `repoListBranches` | HTTP 200, 2 matching rows |
| GET | `repoListTags` | HTTP 200, 3 matching rows |
| POST | `repoSyncForkBranch` | HTTP 204; GET 200 confirmed synced commit |
| GET | `repoSyncForkBranchInfo` | HTTP 200, 1 matching row |
| POST | `repoSyncForkDefault` | HTTP 204; GET 200 confirmed synced commit |
| GET | `repoSyncForkDefaultInfo` | HTTP 200, 1 matching row |
| PATCH | `repoUpdateBranch` | HTTP 204; GET 200 confirmed renamed branch |

### `forgejo.comments` (1 passed)

| Method | Operation | Observed result |
|---|---|---|
| POST | `issueCreateComment` | HTTP 201; GET 200 confirmed comment |

### `forgejo.commits` (18 passed)

| Method | Operation | Observed result |
|---|---|---|
| GET | `GetBlob` | HTTP 200, 1 matching row |
| GET | `GetBlobs` | HTTP 200, 1 matching row |
| GET | `GetTree` | HTTP 200, 2 matching rows |
| GET | `repoCompareDiff` | HTTP 200, 1 matching row |
| POST | `repoCreateStatus` | HTTP 201; GET 200 confirmed commit status |
| DELETE | `repoDeleteGitHook` | HTTP 204; GET 200 confirmed inactive Git hook |
| GET | `repoDownloadCommitDiffOrPatch` | HTTP 200, 1 matching row |
| GET | `repoGetAllCommits` | HTTP 200, 5 matching rows |
| GET | `repoGetCombinedStatusByRef` | HTTP 200, 1 matching row |
| GET | `repoGetCommitPullRequest` | HTTP 200, 1 matching row |
| GET | `repoGetNote` | HTTP 200, 1 matching row |
| GET | `repoGetSingleCommit` | HTTP 200, 1 matching row |
| GET | `repoListAllGitRefs` | HTTP 200, 7 matching rows |
| GET | `repoListGitRefs` | HTTP 200, 1 matching row |
| GET | `repoListStatuses` | HTTP 200, 1 matching row |
| GET | `repoListStatusesByRef` | HTTP 200, 1 matching row |
| DELETE | `repoRemoveNote` | HTTP 204; GET 404 confirmed note removed |
| POST | `repoSetNote` | HTTP 200; GET 200 confirmed commit note |

### `forgejo.discussion` (17 passed)

| Method | Operation | Observed result |
|---|---|---|
| DELETE | `issueDeleteComment` | HTTP 204; GET 404 confirmed comment deleted |
| DELETE | `issueDeleteCommentDeprecated` | HTTP 204; GET 404 confirmed comment deleted |
| DELETE | `issueDeleteCommentReaction` | HTTP 200; GET 200 confirmed Delete reaction |
| DELETE | `issueDeleteIssueCommentAttachment` | HTTP 204; GET 404 confirmed attachment removed |
| DELETE | `issueDeleteIssueReaction` | HTTP 200; GET 200 confirmed Delete reaction |
| PATCH | `issueEditComment` | HTTP 200; GET 200 confirmed edited comment |
| PATCH | `issueEditCommentDeprecated` | HTTP 200; GET 200 confirmed edited comment |
| PATCH | `issueEditIssueCommentAttachment` | HTTP 201; GET 200 confirmed new filename |
| GET | `issueGetComment` | HTTP 200, 1 matching row |
| GET | `issueGetCommentReactions` | HTTP 200, 1 matching row |
| GET | `issueGetComments` | HTTP 200, 2 matching rows |
| GET | `issueGetIssueCommentAttachment` | HTTP 200, 1 matching row |
| GET | `issueGetIssueReactions` | HTTP 200, 1 matching row |
| GET | `issueGetRepoComments` | HTTP 200, 5 matching rows |
| GET | `issueListIssueCommentAttachments` | HTTP 200, 1 matching row |
| POST | `issuePostCommentReaction` | HTTP 201; GET 200 confirmed Post reaction |
| POST | `issuePostIssueReaction` | HTTP 201; GET 200 confirmed Post reaction |

### `forgejo.downloads` (4 passed)

| Method | Operation | Observed result |
|---|---|---|
| GET | `DownloadActionArtifact` | 144 bytes, SHA-256 matched |
| GET | `repoGetActionRunLogs` | 206 bytes, SHA-256 matched |
| GET | `repoGetArchive` | 1114 bytes, SHA-256 matched |
| GET | `repoGetRawFileOrLFS` | 9 bytes, SHA-256 matched |

### `forgejo.federation` (1 passed)

| Method | Operation | Observed result |
|---|---|---|
| GET | `activitypubInstanceActor` | Both instance IDs matched in direct and raw output |

### `forgejo.files` (8 passed)

| Method | Operation | Observed result |
|---|---|---|
| POST | `repoApplyDiffPatch` | HTTP 201; GET 200 confirmed patched content |
| POST | `repoChangeFiles` | HTTP 201; GET 200 confirmed batch content |
| POST | `repoCreateFile` | HTTP 201; GET 200 confirmed Create file |
| DELETE | `repoDeleteFile` | HTTP 200; GET 404 confirmed Delete file |
| GET | `repoGetContents` | HTTP 200, 1 matching row |
| GET | `repoGetContentsList` | HTTP 200, 4 matching rows |
| GET | `repoGetEditorConfig` | HTTP 200, 1 matching row |
| PUT | `repoUpdateFile` | HTTP 200; GET 200 confirmed Update file |

### `forgejo.identity` (13 passed)

| Method | Operation | Observed result |
|---|---|---|
| POST | `userAddEmail` | HTTP 201; GET 200 confirmed secondary address |
| DELETE | `userCurrentDeleteGPGKey` | HTTP 204; GET 200 confirmed GPG key removed |
| DELETE | `userCurrentDeleteKey` | HTTP 204; GET 200 confirmed key revoked |
| GET | `userCurrentGetGPGKey` | HTTP 200, 1 matching row |
| GET | `userCurrentGetKey` | HTTP 200, 1 matching row |
| GET | `userCurrentListGPGKeys` | HTTP 200, 1 matching row |
| GET | `userCurrentListKeys` | HTTP 200, 1 matching row |
| POST | `userCurrentPostGPGKey` | HTTP 201; GET 200 confirmed one GPG key |
| DELETE | `userDeleteEmail` | HTTP 204; GET 200 confirmed secondary address removed |
| DELETE | `userDeleteOAuth2Application` | HTTP 204; GET 404 confirmed application removed |
| GET | `userGetOAuth2Application` | HTTP 200, 1 matching row |
| GET | `userGetOAuth2Applications` | HTTP 200, 1 matching row |
| GET | `userListEmails` | HTTP 200, 1 matching row |

### `forgejo.instance` (17 passed)

| Method | Operation | Observed result |
|---|---|---|
| GET | `getGeneralAPISettings` | HTTP 200, 1 matching row |
| GET | `getGeneralAttachmentSettings` | HTTP 200, 1 matching row |
| GET | `getGeneralRepositorySettings` | HTTP 200, 1 matching row |
| GET | `getGeneralUISettings` | HTTP 200, 1 matching row |
| GET | `getGitignoreTemplateInfo` | HTTP 200, 1 matching row |
| GET | `getLabelTemplateInfo` | HTTP 200, 18 matching rows |
| GET | `getLicenseTemplateInfo` | HTTP 200, 1 matching row |
| GET | `getNodeInfo` | HTTP 200, 1 matching row |
| GET | `getSSHSigningKey` | HTTP 200, 1 matching row |
| GET | `getSigningKey` | HTTP 200, 1 matching row |
| GET | `getVersion` | HTTP 200, 1 matching row |
| GET | `listGitignoresTemplates` | HTTP 200, 297 matching rows |
| GET | `listLabelTemplates` | HTTP 200, 2 matching rows |
| GET | `listLicenseTemplates` | HTTP 200, 776 matching rows |
| POST | `renderMarkdown` | HTML heading returned |
| POST | `renderMarkdownRaw` | HTML heading returned |
| POST | `renderMarkup` | HTML heading returned |

### `forgejo.issues` (25 passed)

| Method | Operation | Observed result |
|---|---|---|
| PUT | `issueAddSubscription` | HTTP 201; GET 200 confirmed Add issue subscription |
| GET | `issueCheckSubscription` | HTTP 200, 1 matching row |
| POST | `issueCreateIssueBlocking` | HTTP 201; GET 200 confirmed Create Blocking |
| POST | `issueCreateIssueDependencies` | HTTP 201; GET 200 confirmed Create Dependencies |
| DELETE | `issueDelete` | HTTP 204; GET 404 confirmed test issue deleted |
| DELETE | `issueDeleteIssueAttachment` | HTTP 204; GET 404 confirmed attachment removed |
| DELETE | `issueDeleteSubscription` | HTTP 201; GET 200 confirmed Delete issue subscription |
| PATCH | `issueEditIssue` | HTTP 201; GET 200 confirmed title updated |
| PATCH | `issueEditIssueAttachment` | HTTP 201; GET 200 confirmed new filename |
| POST | `issueEditIssueDeadline` | HTTP 201; GET 200 confirmed due_date updated |
| GET | `issueGetCommentsAndTimeline` | HTTP 200, 16 matching rows |
| GET | `issueGetIssue` | HTTP 200, 1 matching row |
| GET | `issueGetIssueAttachment` | HTTP 200, 1 matching row |
| GET | `issueListBlocks` | HTTP 200, 1 matching row |
| GET | `issueListIssueAttachments` | HTTP 200, 1 matching row |
| GET | `issueListIssueDependencies` | HTTP 200, 1 matching row |
| DELETE | `issueRemoveIssueBlocking` | HTTP 201; GET 200 confirmed Remove Blocking |
| DELETE | `issueRemoveIssueDependencies` | HTTP 201; GET 200 confirmed Remove Dependencies |
| GET | `issueSearchIssues` | HTTP 200, 5 matching rows |
| GET | `issueSubscriptions` | HTTP 200, 1 matching row |
| PUT | `lockIssue` | HTTP 204; GET 200 confirmed is_locked updated |
| PATCH | `moveIssuePin` | HTTP 204; GET 200 confirmed pinned second |
| POST | `pinIssue` | HTTP 204; GET 200 confirmed pinned first |
| DELETE | `unlockIssue` | HTTP 204; GET 200 confirmed is_locked updated |
| DELETE | `unpinIssue` | HTTP 204; GET 200 confirmed unpinned |

### `forgejo.members` (17 passed)

| Method | Operation | Observed result |
|---|---|---|
| GET | `orgCheckQuota` | HTTP 200, 1 matching row |
| DELETE | `orgConcealMember` | HTTP 204; GET 404 confirmed private member |
| POST | `orgCreateLabel` | HTTP 201; GET 200 confirmed label created |
| DELETE | `orgDeleteLabel` | HTTP 204; GET 404 confirmed label deleted |
| DELETE | `orgDeleteMember` | HTTP 204; GET 404 confirmed organization member removed |
| PATCH | `orgEditLabel` | HTTP 200; GET 200 confirmed label edited |
| GET | `orgGetLabel` | HTTP 200, 1 matching row |
| GET | `orgGetQuota` | HTTP 200, 1 matching row |
| GET | `orgIsMember` | HTTP 204, 1 matching row |
| GET | `orgIsPublicMember` | HTTP 404, 1 matching row |
| GET | `orgListLabels` | HTTP 200, 1 matching row |
| GET | `orgListMembers` | HTTP 200, 1 matching row |
| GET | `orgListPublicMembers` | HTTP 200, 1 matching row |
| GET | `orgListQuotaArtifacts` | HTTP 200, 0 matching rows |
| GET | `orgListQuotaAttachments` | HTTP 200, 0 matching rows |
| GET | `orgListQuotaPackages` | HTTP 200, 0 matching rows |
| PUT | `orgPublicizeMember` | HTTP 204; GET 204 confirmed public member |

### `forgejo.notifications` (7 passed)

| Method | Operation | Observed result |
|---|---|---|
| GET | `notifyGetList` | HTTP 200, 4 matching rows |
| GET | `notifyGetRepoList` | HTTP 200, 2 matching rows |
| GET | `notifyGetThread` | HTTP 200, 1 matching row |
| GET | `notifyNewAvailable` | HTTP 200, 1 matching row |
| PUT | `notifyReadList` | HTTP 205; GET 200 confirmed read notification |
| PUT | `notifyReadRepoList` | HTTP 205; GET 200 confirmed read notification |
| PATCH | `notifyReadThread` | HTTP 205; GET 200 confirmed read notification |

### `forgejo.organizations` (19 passed)

| Method | Operation | Observed result |
|---|---|---|
| POST | `createOrgRepo` | HTTP 201; GET 200 confirmed organization repository |
| POST | `createOrgRepoDeprecated` | HTTP 201; GET 200 confirmed organization repository |
| PUT | `orgBlockUser` | HTTP 204; GET 200 confirmed Block test user |
| POST | `orgCreate` | HTTP 201; GET 200 confirmed new organization |
| DELETE | `orgDelete` | HTTP 204; GET 404 confirmed organization deleted |
| DELETE | `orgDeleteAvatar` | HTTP 204; GET 200 confirmed default avatar |
| DELETE | `orgDeleteHook` | HTTP 204; GET 404 confirmed hook deleted |
| PATCH | `orgEdit` | HTTP 200; GET 200 confirmed description |
| GET | `orgGet` | HTTP 200, 1 matching row |
| GET | `orgGetAll` | HTTP 200, 2 matching rows |
| GET | `orgGetUserPermissions` | HTTP 200, 1 matching row |
| GET | `orgListActivityFeeds` | HTTP 200, 30 matching rows |
| GET | `orgListBlockedUsers` | HTTP 200, 1 matching row |
| GET | `orgListCurrentUserOrgs` | HTTP 200, 1 matching row |
| GET | `orgListRepos` | HTTP 200, 4 matching rows |
| GET | `orgListUserOrgs` | HTTP 200, 1 matching row |
| PUT | `orgUnblockUser` | HTTP 204; GET 200 confirmed Unblock test user |
| POST | `orgUpdateAvatar` | HTTP 204; GET 200 confirmed custom avatar |
| POST | `renameOrg` | HTTP 204; GET 200 confirmed new name |

### `forgejo.packages` (6 passed)

| Method | Operation | Observed result |
|---|---|---|
| DELETE | `deletePackage` | HTTP 204; GET 404 confirmed package removed |
| GET | `getPackage` | HTTP 200, 1 matching row |
| POST | `linkPackage` | HTTP 201; GET 200 confirmed linked package |
| GET | `listPackageFiles` | HTTP 200, 1 matching row |
| GET | `listPackages` | HTTP 200, 1 matching row |
| POST | `unlinkPackage` | HTTP 204; GET 200 confirmed unlinked package |

### `forgejo.people` (13 passed)

| Method | Operation | Observed result |
|---|---|---|
| GET | `userCheckFollowing` | HTTP 204, 1 matching row |
| GET | `userGet` | HTTP 200, 1 matching row |
| GET | `userGetHeatmapData` | HTTP 200, 1 matching row |
| GET | `userListActivityFeeds` | HTTP 200, 30 matching rows |
| GET | `userListFollowers` | HTTP 200, 1 matching row |
| GET | `userListFollowing` | HTTP 200, 1 matching row |
| GET | `userListGPGKeys` | HTTP 200, 1 matching row |
| GET | `userListKeys` | HTTP 200, 1 matching row |
| GET | `userListRepos` | HTTP 200, 5 matching rows |
| GET | `userListStarred` | HTTP 200, 1 matching row |
| GET | `userListSubscriptions` | HTTP 200, 9 matching rows |
| GET | `userListTeams` | HTTP 200, 1 matching row |
| GET | `userSearch` | HTTP 200, 4 matching rows |

### `forgejo.planning` (15 passed)

| Method | Operation | Observed result |
|---|---|---|
| POST | `issueAddLabel` | HTTP 200; GET 200 confirmed label present |
| DELETE | `issueClearLabels` | HTTP 204; GET 200 confirmed label absent |
| POST | `issueCreateLabel` | HTTP 201; GET 200 confirmed label created |
| POST | `issueCreateMilestone` | HTTP 201; GET 200 confirmed milestone created |
| DELETE | `issueDeleteLabel` | HTTP 204; GET 404 confirmed label deleted |
| DELETE | `issueDeleteMilestone` | HTTP 204; GET 404 confirmed milestone deleted |
| PATCH | `issueEditLabel` | HTTP 200; GET 200 confirmed label edited |
| PATCH | `issueEditMilestone` | HTTP 200; GET 200 confirmed milestone edited |
| GET | `issueGetLabel` | HTTP 200, 1 matching row |
| GET | `issueGetLabels` | HTTP 200, 1 matching row |
| GET | `issueGetMilestone` | HTTP 200, 1 matching row |
| GET | `issueGetMilestonesList` | HTTP 200, 1 matching row |
| GET | `issueListLabels` | HTTP 200, 1 matching row |
| DELETE | `issueRemoveLabel` | HTTP 204; GET 200 confirmed label absent |
| PUT | `issueReplaceLabels` | HTTP 200; GET 200 confirmed label present |

### `forgejo.profile` (26 passed)

| Method | Operation | Observed result |
|---|---|---|
| GET | `getUserSettings` | HTTP 200, 1 matching row |
| PATCH | `updateUserSettings` | HTTP 200; GET 200 confirmed location |
| PUT | `userBlockUser` | HTTP 204; GET 200 confirmed Block test user |
| GET | `userCheckQuota` | HTTP 200, 1 matching row |
| POST | `userCurrentActivityPubFollow` | HTTP 204, peer inbox 202 and callback 204 |
| GET | `userCurrentCheckFollowing` | HTTP 204, 1 matching row |
| GET | `userCurrentCheckStarring` | HTTP 204, 1 matching row |
| DELETE | `userCurrentDeleteFollow` | HTTP 204; GET 404 confirmed follow removed |
| DELETE | `userCurrentDeleteStar` | HTTP 204; GET 404 confirmed star removed |
| GET | `userCurrentListFollowers` | HTTP 200, 1 matching row |
| GET | `userCurrentListFollowing` | HTTP 200, 1 matching row |
| GET | `userCurrentListStarred` | HTTP 200, 1 matching row |
| GET | `userCurrentListSubscriptions` | HTTP 200, 9 matching rows |
| PUT | `userCurrentPutFollow` | HTTP 204; GET 204 confirmed follow |
| PUT | `userCurrentPutStar` | HTTP 204; GET 204 confirmed star |
| GET | `userCurrentTrackedTimes` | HTTP 200, 1 matching row |
| DELETE | `userDeleteAvatar` | HTTP 204; GET 200 confirmed default avatar |
| DELETE | `userDeleteHook` | HTTP 204; GET 404 confirmed hook deleted |
| GET | `userGetQuota` | HTTP 200, 1 matching row |
| GET | `userGetStopWatches` | HTTP 200, same stopwatch and elapsed time within direct readings |
| GET | `userListBlockedUsers` | HTTP 200, 1 matching row |
| GET | `userListQuotaArtifacts` | HTTP 200, 0 matching rows |
| GET | `userListQuotaAttachments` | HTTP 200, 0 matching rows |
| GET | `userListQuotaPackages` | HTTP 200, 1 matching row |
| PUT | `userUnblockUser` | HTTP 204; GET 200 confirmed Unblock test user |
| POST | `userUpdateAvatar` | HTTP 204; GET 200 confirmed custom avatar |

### `forgejo.projects` (21 passed)

| Method | Operation | Observed result |
|---|---|---|
| POST | `createCurrentUserRepo` | HTTP 201; GET 200 confirmed user repository |
| POST | `generateRepo` | HTTP 201; GET 200 confirmed generated repository |
| POST | `repoConvert` | HTTP 200; GET 200 confirmed converted repository |
| DELETE | `repoDelete` | HTTP 204; GET 404 confirmed deleted repository |
| DELETE | `repoDeleteAvatar` | HTTP 204; GET 200 confirmed default avatar |
| DELETE | `repoDeletePushMirror` | HTTP 204; GET 200 confirmed push mirror deleted |
| PATCH | `repoEdit` | HTTP 200; GET 200 confirmed template enabled |
| GET | `repoGetByID` | HTTP 200, 1 matching row |
| GET | `repoGetIssueConfig` | HTTP 200, 1 matching row |
| GET | `repoGetIssueTemplates` | HTTP 200, 0 matching rows |
| GET | `repoGetLanguages` | HTTP 200, 1 matching row |
| GET | `repoListActivityFeeds` | HTTP 200, 25 matching rows |
| POST | `repoMirrorSync` | HTTP 200; GET 200 confirmed peer commit pulled |
| GET | `repoNewPinAllowed` | HTTP 200, 1 matching row |
| POST | `repoPushMirrorSync` | HTTP 200; GET 200 confirmed commit pushed to peer |
| GET | `repoSigningKey` | HTTP 200, 1 matching row |
| POST | `repoUpdateAvatar` | HTTP 204; GET 200 confirmed custom avatar |
| GET | `repoValidateIssueConfig` | HTTP 200, 1 matching row |
| GET | `userCurrentCheckSubscription` | HTTP 200, 1 matching row |
| DELETE | `userCurrentDeleteSubscription` | HTTP 204; GET 200 confirmed Delete repository subscription |
| PUT | `userCurrentPutSubscription` | HTTP 200; GET 200 confirmed Put repository subscription |

### `forgejo.protection` (10 passed)

| Method | Operation | Observed result |
|---|---|---|
| POST | `repoCreateBranchProtection` | HTTP 201; GET 200 confirmed file patterns |
| POST | `repoCreateTagProtection` | HTTP 201; GET 200 confirmed tag protection |
| DELETE | `repoDeleteBranchProtection` | HTTP 204; GET 404 confirmed rule removed |
| DELETE | `repoDeleteTagProtection` | HTTP 204; GET 404 confirmed tag rule removed |
| PATCH | `repoEditBranchProtection` | HTTP 200; GET 200 confirmed one approval |
| PATCH | `repoEditTagProtection` | HTTP 200; GET 200 confirmed tag pattern |
| GET | `repoGetBranchProtection` | HTTP 200, 1 matching row |
| GET | `repoGetTagProtection` | HTTP 200, 1 matching row |
| GET | `repoListBranchProtection` | HTTP 200, 1 matching row |
| GET | `repoListTagProtection` | HTTP 200, 1 matching row |

### `forgejo.pulls` (11 passed)

| Method | Operation | Observed result |
|---|---|---|
| DELETE | `repoCancelScheduledAutoMerge` | Unmerged; Forgejo returned 404 for the removed schedule |
| POST | `repoCreatePullRequest` | HTTP 201; GET 200 confirmed new pull request |
| GET | `repoDownloadPullDiffOrPatch` | HTTP 200, 1 matching row |
| PATCH | `repoEditPullRequest` | HTTP 201; GET 200 confirmed title updated |
| GET | `repoGetPullRequestByBaseHead` | HTTP 200, 1 matching row |
| GET | `repoGetPullRequestCommits` | HTTP 200, 1 matching row |
| GET | `repoGetPullRequestFiles` | HTTP 200, 1 matching row |
| GET | `repoListPinnedPullRequests` | HTTP 200, 0 matching rows |
| POST | `repoMergePullRequest` | HTTP 200; GET 200 confirmed merged pull request |
| GET | `repoPullRequestIsMerged` | HTTP 404, 1 matching row |
| POST | `repoUpdatePullRequest` | HTTP 200; GET 200 confirmed branch updated |

### `forgejo.quotas` (16 passed)

| Method | Operation | Observed result |
|---|---|---|
| PUT | `adminAddRuleToQuotaGroup` | HTTP 204; GET 200 confirmed assigned rule |
| PUT | `adminAddUserToQuotaGroup` | HTTP 204; GET 200 confirmed user assigned |
| POST | `adminCreateQuotaGroup` | HTTP 201; GET 200 confirmed group |
| POST | `adminCreateQuotaRule` | HTTP 201; GET 200 confirmed rule limit |
| DELETE | `adminDeleteQuotaGroup` | HTTP 204; GET 404 confirmed group removed |
| DELETE | `adminDeleteQuotaRule` | HTTP 204; GET 404 confirmed rule removed |
| PATCH | `adminEditQuotaRule` | HTTP 200; GET 200 confirmed updated limit |
| GET | `adminGetQuotaGroup` | HTTP 200, 1 matching row |
| GET | `adminGetQuotaRule` | HTTP 200, 1 matching row |
| GET | `adminGetUserQuota` | HTTP 200, 1 matching row |
| GET | `adminListQuotaGroups` | HTTP 200, 1 matching row |
| GET | `adminListQuotaRules` | HTTP 200, 1 matching row |
| GET | `adminListUsersInQuotaGroup` | HTTP 200, 1 matching row |
| DELETE | `adminRemoveRuleFromQuotaGroup` | HTTP 204; GET 200 confirmed rule removed |
| DELETE | `adminRemoveUserFromQuotaGroup` | HTTP 204; GET 200 confirmed user removed |
| POST | `adminSetUserQuotaGroups` | HTTP 204; GET 200 confirmed assigned groups |

### `forgejo.releases` (10 passed)

| Method | Operation | Observed result |
|---|---|---|
| POST | `repoCreateRelease` | HTTP 201; GET 200 confirmed release created |
| DELETE | `repoDeleteRelease` | HTTP 204; GET 404 confirmed release deleted |
| DELETE | `repoDeleteReleaseAttachment` | HTTP 204; GET 404 confirmed attachment removed |
| DELETE | `repoDeleteReleaseByTag` | HTTP 204; GET 404 confirmed release removed |
| PATCH | `repoEditRelease` | HTTP 200; GET 200 confirmed release edited |
| PATCH | `repoEditReleaseAttachment` | HTTP 201; GET 200 confirmed new filename |
| GET | `repoGetRelease` | HTTP 200, 1 matching row |
| GET | `repoGetReleaseAttachment` | HTTP 200, 1 matching row |
| GET | `repoGetReleaseByTag` | HTTP 200, 1 matching row |
| GET | `repoListReleases` | HTTP 200, 1 matching row |

### `forgejo.repository` (12 passed)

| Method | Operation | Observed result |
|---|---|---|
| GET | `ListActionRuns` | HTTP 200, 1 matching row |
| POST | `issueCreateIssue` (`createIssue`) | HTTP 201; GET 200 confirmed created issue |
| GET | `issueListIssues` (`issues`) | HTTP 200, 4 matching rows |
| GET | `repoGet` (`repository`) | HTTP 200, 1 matching row |
| GET | `repoGetLatestRelease` | HTTP 200, 1 matching row |
| GET | `repoGetPullRequest` (`pullRequest`) | HTTP 200, 1 matching row |
| GET | `repoGetRawFile` (`file`) | 9 bytes, SHA-256 matched |
| GET | `repoListPullRequests` (`pullRequests`) | HTTP 200, 1 matching row |
| GET | `repoListReleaseAttachments` | HTTP 200, 1 matching row |
| GET | `repoSearch` | HTTP 200, 1 matching row |
| GET | `userCurrentListRepos` | HTTP 200, 9 matching rows |
| GET | `userGetCurrent` | HTTP 200, 1 matching row |

### `forgejo.reviews` (13 passed)

| Method | Operation | Observed result |
|---|---|---|
| POST | `repoCreatePullReview` | HTTP 200; GET 200 confirmed draft review |
| POST | `repoCreatePullReviewComment` | HTTP 200; GET 200 confirmed review note |
| POST | `repoCreatePullReviewRequests` | HTTP 201; GET 200 confirmed Create reviewer request |
| DELETE | `repoDeletePullReview` | HTTP 204; GET 200 confirmed draft deleted |
| DELETE | `repoDeletePullReviewComment` | HTTP 204; GET 200 confirmed deleted review note |
| DELETE | `repoDeletePullReviewRequests` | HTTP 204; GET 200 confirmed Delete reviewer request |
| POST | `repoDismissPullReview` | HTTP 200; GET 200 confirmed dismissal |
| GET | `repoGetPullReview` | HTTP 200, 1 matching row |
| GET | `repoGetPullReviewComment` | HTTP 200, 1 matching row |
| GET | `repoGetPullReviewComments` | HTTP 200, 1 matching row |
| GET | `repoListPullReviews` | HTTP 200, 1 matching row |
| POST | `repoSubmitPullReview` | HTTP 200; GET 200 confirmed approved review |
| POST | `repoUnDismissPullReview` | HTTP 200; GET 200 confirmed dismissal reversed |

### `forgejo.runners` (12 passed)

| Method | Operation | Observed result |
|---|---|---|
| DELETE | `deleteOrgRunner` | HTTP 204; GET 404 confirmed runner removed |
| DELETE | `deleteRepoRunner` | HTTP 204; GET 404 confirmed runner removed |
| DELETE | `deleteUserRunner` | HTTP 204; GET 404 confirmed runner removed |
| GET | `getOrgRunner` | HTTP 200, 1 matching row |
| GET | `getOrgRunners` | HTTP 200, 1 matching row |
| GET | `getRepoRunner` | HTTP 200, 1 matching row |
| GET | `getRepoRunners` | HTTP 200, 1 matching row |
| GET | `getUserRunner` | HTTP 200, 1 matching row |
| GET | `getUserRunners` | HTTP 200, 1 matching row |
| GET | `orgSearchRunJobs` | HTTP 200, 1 matching row |
| GET | `repoSearchRunJobs` | HTTP 200, 1 matching row |
| GET | `userSearchRunJobs` | HTTP 200, 0 matching rows |

### `forgejo.teams` (15 passed)

| Method | Operation | Observed result |
|---|---|---|
| PUT | `orgAddTeamMember` | HTTP 204; GET 200 confirmed team member |
| PUT | `orgAddTeamRepository` | HTTP 204; GET 200 confirmed repository assigned |
| POST | `orgCreateTeam` | HTTP 201; GET 200 confirmed new team |
| DELETE | `orgDeleteTeam` | HTTP 204; GET 404 confirmed team deleted |
| PATCH | `orgEditTeam` | HTTP 200; GET 200 confirmed team description |
| GET | `orgGetTeam` | HTTP 200, 1 matching row |
| GET | `orgListTeamActivityFeeds` | HTTP 200, 30 matching rows |
| GET | `orgListTeamMember` | HTTP 200, 1 matching row |
| GET | `orgListTeamMembers` | HTTP 200, 1 matching row |
| GET | `orgListTeamRepo` | HTTP 200, 1 matching row |
| GET | `orgListTeamRepos` | HTTP 200, 4 matching rows |
| GET | `orgListTeams` | HTTP 200, 1 matching row |
| DELETE | `orgRemoveTeamMember` | HTTP 204; GET 404 confirmed member removed |
| DELETE | `orgRemoveTeamRepository` | HTTP 204; GET 404 confirmed repository unassigned |
| GET | `teamSearch` | HTTP 200, 1 matching row |

### `forgejo.time` (7 passed)

| Method | Operation | Observed result |
|---|---|---|
| POST | `issueAddTime` | HTTP 200; GET 200 confirmed 75 seconds |
| DELETE | `issueDeleteStopWatch` | HTTP 204; GET 200 confirmed discarded stopwatch |
| DELETE | `issueDeleteTime` | HTTP 204; GET 200 confirmed time entry deleted |
| DELETE | `issueResetTime` | HTTP 204; GET 200 confirmed no remaining entries |
| POST | `issueStartStopWatch` | HTTP 201; GET 200 confirmed running stopwatch |
| POST | `issueStopStopWatch` | HTTP 201; GET 200 confirmed stopped stopwatch |
| GET | `issueTrackedTimes` | HTTP 200, 1 matching row |

### `forgejo.uploads` (3 passed)

| Method | Operation | Observed result |
|---|---|---|
| POST | `issueCreateIssueAttachment` | ID and stored bytes matched |
| POST | `issueCreateIssueCommentAttachment` | ID and stored bytes matched |
| POST | `repoCreateReleaseAttachment` | ID and stored bytes matched |

### `forgejo.variables` (21 passed)

| Method | Operation | Observed result |
|---|---|---|
| POST | `createOrgVariable` | HTTP 204; GET 200 confirmed variable value one |
| POST | `createRepoVariable` | HTTP 204; GET 200 confirmed variable value one |
| POST | `createUserVariable` | HTTP 204; GET 200 confirmed variable value one |
| DELETE | `deleteOrgSecret` | HTTP 204; GET 200 confirmed secret removed |
| DELETE | `deleteOrgVariable` | HTTP 204; GET 404 confirmed variable removed |
| DELETE | `deleteRepoSecret` | HTTP 204; GET 200 confirmed secret removed |
| DELETE | `deleteRepoVariable` | HTTP 204; GET 404 confirmed variable removed |
| DELETE | `deleteUserSecret` | HTTP 204; GET 200 confirmed secret removed |
| DELETE | `deleteUserVariable` | HTTP 204; GET 404 confirmed variable removed |
| GET | `getOrgVariable` | HTTP 200, 1 matching row |
| GET | `getOrgVariablesList` | HTTP 200, 1 matching row |
| GET | `getRepoVariable` | HTTP 200, 1 matching row |
| GET | `getRepoVariablesList` | HTTP 200, 1 matching row |
| GET | `getUserVariable` | HTTP 200, 1 matching row |
| GET | `getUserVariablesList` | HTTP 200, 1 matching row |
| GET | `orgListActionsSecrets` | HTTP 200, 1 matching row |
| GET | `repoListActionsSecrets` | HTTP 200, 1 matching row |
| PUT | `updateOrgVariable` | HTTP 204; GET 200 confirmed variable value two |
| PUT | `updateRepoVariable` | HTTP 204; GET 200 confirmed variable value two |
| PUT | `updateUserVariable` | HTTP 204; GET 200 confirmed variable value two |
| GET | `userListActionsSecrets` | HTTP 200, 1 matching row |

### `forgejo.wiki` (6 passed)

| Method | Operation | Observed result |
|---|---|---|
| POST | `repoCreateWikiPage` | HTTP 201; GET 200 confirmed Create wiki content |
| DELETE | `repoDeleteWikiPage` | HTTP 204; GET 404 confirmed page deleted |
| PATCH | `repoEditWikiPage` | HTTP 200; GET 200 confirmed Edit wiki content |
| GET | `repoGetWikiPage` | HTTP 200, 1 matching row |
| GET | `repoGetWikiPageRevisions` | HTTP 200, 1 matching row |
| GET | `repoGetWikiPages` | HTTP 200, 1 matching row |

## Lookup grants

Each entry identifies one optional `choices:` permission and the number of
choices returned for its test data. Counts refer to the tested response,
not the total number of records in the instance.

| Node kind | Permission keys and returned choices |
|---|---|
| `forgejo.access` | `deployKey` (1), `filterKeyId` (1), `owner` (3), `repo` (10), `repository` (5) |
| `forgejo.accounts` | `pathId` (1) |
| `forgejo.actions` | `lookupRun` (1), `owner` (3), `pathArtifactId` (1), `pathJobId` (1), `pathRunId` (1), `repo` (10), `repository` (5) |
| `forgejo.activity` | `owner` (3), `repo` (10), `repository` (5) |
| `forgejo.admin` | `owner` (3), `pathRunnerId` (1), `pathTask` (25), `repo` (10), `repository` (5) |
| `forgejo.branches` | `owner` (3), `pathBranch` (2), `pathTag` (4), `repo` (10), `repository` (5) |
| `forgejo.comments` | `number` (4), `owner` (3), `repo` (10), `repository` (5) |
| `forgejo.commits` | `owner` (3), `repo` (10), `repository` (5) |
| `forgejo.discussion` | `owner` (3), `pathAttachmentId` (1), `pathId` (6), `pathIndex` (4), `repo` (10), `repository` (5) |
| `forgejo.downloads` | `owner` (3), `pathArtifactId` (1), `pathRunId` (1), `repo` (10), `repository` (5) |
| `forgejo.files` | `owner` (3), `repo` (10), `repository` (5) |
| `forgejo.identity` | `gpgKey` (1), `oauthApp` (1), `sshKey` (1) |
| `forgejo.issues` | `bodyIndexRequired` (3), `bodyMilestone` (1), `filterPriorityRepoId` (10), `owner` (3), `pathAttachmentId` (1), `pathIndex` (4), `repo` (10), `repository` (5) |
| `forgejo.members` | `pathId` (1) |
| `forgejo.notifications` | `owner` (3), `pathId` (4), `repo` (10), `repository` (5) |
| `forgejo.people` | `filterUid` (3) |
| `forgejo.planning` | `owner` (3), `pathIdentifier` (1), `pathIndex` (4), `planningLabel` (1), `planningMilestone` (1), `repo` (10), `repository` (5) |
| `forgejo.profile` | `owner` (3), `repo` (10), `repository` (5) |
| `forgejo.projects` | `owner` (3), `pathId` (10), `repo` (10), `repository` (5) |
| `forgejo.protection` | `owner` (3), `pathId` (1), `repo` (10), `repository` (5) |
| `forgejo.pulls` | `bodyMilestone` (1), `owner` (3), `pathIndex` (1), `repo` (10), `repository` (5) |
| `forgejo.releases` | `owner` (3), `pathAttachmentId` (1), `pathId` (1), `pathTag` (4), `repo` (10), `repository` (5) |
| `forgejo.repository` | `labelId` (1), `labels` (1), `number` (1), `owner` (3), `ref` (2), `releaseId` (1), `repo` (10), `repository` (5) |
| `forgejo.reviews` | `owner` (3), `pathComment` (1), `pathId` (1), `pathIndex` (1), `repo` (10), `repository` (5) |
| `forgejo.runners` | `owner` (3), `repo` (10), `repository` (5), `runnerOrg` (1), `runnerRepo` (1), `runnerUser` (1) |
| `forgejo.teams` | `owner` (3), `pathId` (1), `repo` (10), `repository` (5) |
| `forgejo.time` | `owner` (3), `pathId` (1), `pathIndex` (4), `repo` (10), `repository` (5) |
| `forgejo.uploads` | `owner` (3), `pathIndex` (4), `repo` (10), `repository` (5), `uploadComment` (6), `uploadRelease` (1) |
| `forgejo.variables` | `owner` (3), `repo` (10), `repository` (5) |
| `forgejo.wiki` | `owner` (3), `pathPageName` (1), `repo` (10), `repository` (5) |
