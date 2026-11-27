import type { ReactNode } from 'react'

type Props = {
  title: string
  description: string
  children: ReactNode
  footer: ReactNode
  error?: string | null
}

export function FormStep({ title, description, children, footer, error }: Props) {
  return (
    <>
      <section className="panel panel-step" aria-labelledby="step-heading">
        <div className="panel-inner">
          <h2 id="step-heading">{title}</h2>
          <p className="panel-lead">{description}</p>
          {error ? <div className="error-banner">{error}</div> : null}
          {children}
        </div>
      </section>
      <footer className="form-footer">{footer}</footer>
    </>
  )
}
