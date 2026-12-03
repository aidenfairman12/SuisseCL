import { Redirect } from "@/components/redirect";

// The glossary is a tab of the audit now.
export default function Glossary() {
  return <Redirect to="/audit/?tab=glossary" label="the audit's glossary" />;
}
