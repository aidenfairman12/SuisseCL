import { CommunityPage } from "@/components/community/community-page";
import { PageHeader } from "@/components/page-shell";

export default function Community() {
  return (
    <>
      <PageHeader title="Energy community" page="community" />
      <CommunityPage />
    </>
  );
}
