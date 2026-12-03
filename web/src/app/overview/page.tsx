import { Redirect } from "@/components/redirect";

// The overview repeated the six-building study's own page.
export default function Overview() {
  return <Redirect to="/district/" label="the six-building district" />;
}
