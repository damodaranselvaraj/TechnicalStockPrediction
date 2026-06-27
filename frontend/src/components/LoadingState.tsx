import { Box, Spinner } from '@cloudscape-design/components';

export default function LoadingState() {
  return (
    <Box textAlign="center" padding={{ vertical: 'xxl' }}>
      <Spinner size="large" />
      <Box variant="p" padding={{ top: 's' }}>
        Scanning stocks...
      </Box>
    </Box>
  );
}
